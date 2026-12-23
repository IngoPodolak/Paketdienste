"""Das Paketbuch: führt Mails, Dienst-Integrationen und Handeinträge zusammen.

Bewusst ohne Zugriff auf Home Assistant, damit die Regeln einzeln testbar sind.
"""

from __future__ import annotations

from collections.abc import Iterable
from datetime import date, datetime, time, timedelta, tzinfo
from typing import Any
from uuid import uuid4

from .const import (
    AT_PICKUP,
    CARRIERS,
    DELIVERED,
    HISTORY_DAYS,
    IN_TRANSIT,
    OUT_FOR_DELIVERY,
    PROBLEM,
    REGISTERED,
    RETURNING,
    STALE_DAYS,
    STALE_DAYS_SHOP,
    UNKNOWN,
)
from .parsers import SHOPS, Update, carrier_of, normalize, tracking_url

Record = dict[str, Any]
NO_PLAN = (AT_PICKUP, DELIVERED, RETURNING)
STEP = {REGISTERED: 1, IN_TRANSIT: 2, UNKNOWN: 2, PROBLEM: 2, RETURNING: 2,
        OUT_FOR_DELIVERY: 3, AT_PICKUP: 4, DELIVERED: 4}


def _iso(value: datetime | date | None) -> str | None:
    return value.isoformat() if value else None


def _dt(value: str | None, tz: tzinfo) -> datetime | None:
    if not value:
        return None
    try:
        parsed = datetime.fromisoformat(value)
    except (TypeError, ValueError):
        return None
    return parsed.astimezone(tz) if parsed.tzinfo else parsed.replace(tzinfo=tz)


class ParcelBook:
    """Alle bekannten Pakete."""

    def __init__(self, tz: tzinfo, records: Iterable[Record] = ()) -> None:
        self.tz = tz
        self.records: dict[str, Record] = {r["id"]: r for r in records}

    # --- Suchen und Anlegen ---

    def _new(self, now: datetime, **values: Any) -> Record:
        record: Record = {
            "id": uuid4().hex[:12],
            "tracks": [],
            "order": None,
            "shipment": None,
            "carrier": None,
            "shop": None,
            "name": None,
            "sender": None,
            "contents": None,
            "mail": {},
            "live": None,
            "manual": False,
            "hidden": False,
            "done": False,
            "first_seen": _iso(now),
            "changed": _iso(now),
            "delivered_at": None,
            "stops_max": None,
            "history": [],
            "handed": None,
            **values,
        }
        self.records[record["id"]] = record
        return record

    def by_track(self, tracks: Iterable[str]) -> Record | None:
        """Paket mit einer dieser Nummern; doppelte Einträge werden vereint."""
        wanted = {normalize(t) for t in tracks if t}
        hits = [r for r in self.records.values() if wanted & set(r["tracks"])]
        for extra in hits[1:]:
            self._merge(hits[0], extra)
        return hits[0] if hits else None

    def _by_order(self, order: str | None, shipment: str | None) -> list[Record]:
        if not order:
            return []
        hits = [r for r in self.records.values() if r["order"] == order]
        if shipment:
            exact = [r for r in hits if r["shipment"] == shipment]
            return exact or [r for r in hits if r["shipment"] is None]
        return hits

    def _merge(self, keep: Record, drop: Record) -> None:
        """``drop`` in ``keep`` aufgehen lassen."""
        keep["tracks"] = list(dict.fromkeys([*keep["tracks"], *drop["tracks"]]))
        for key in ("order", "shipment", "shop", "name", "sender", "contents", "live", "delivered_at"):
            keep[key] = keep[key] or drop[key]
        for slot, value in drop["mail"].items():
            if slot not in keep["mail"] or keep["mail"][slot]["at"] < value["at"]:
                keep["mail"][slot] = value
        keep["history"] = sorted(
            [*keep["history"], *(h for h in drop["history"] if h not in keep["history"])],
            key=lambda h: h["at"],
        )
        keep["manual"] = keep["manual"] or drop["manual"]
        keep["hidden"] = keep["hidden"] or drop["hidden"]
        keep["first_seen"] = min(keep["first_seen"], drop["first_seen"])
        self.records.pop(drop["id"], None)

    # --- Quelle: Mails ---

    def apply_mail(self, update: Update) -> Record | None:
        """Eine ausgewertete Mail eintragen."""
        record = self.by_track(update.tracks) if update.tracks else None
        if record is None:
            hits = self._by_order(update.order, update.shipment)
            if update.tracks:
                hits = [r for r in hits if not r["tracks"]]
            elif len(hits) > 1:
                # Mehrere Pakete einer Bestellung: nicht raten, welches gemeint ist.
                return None
            record = hits[0] if hits else None
        if record is None and update.shop == "joybuy" and update.status == DELIVERED:
            # Joybuy nennt in dieser Mail eine andere Bestellnummer als beim Versand.
            open_ones = [
                r for r in self.records.values()
                if r["shop"] == "joybuy" and self.status(r, update.at) != DELIVERED
            ]
            if len(open_ones) != 1:
                return None
            record = open_ones[0]
            update.order = record["order"]
        if record is None:
            record = self._new(update.at)
        slot = "shop" if update.source in SHOPS or record["shop"] == update.source else "carrier"
        record["tracks"] = list(dict.fromkeys([*record["tracks"], *update.tracks]))
        for key in ("order", "shipment", "shop"):
            record[key] = record[key] or getattr(update, key)
        for key in ("sender", "contents"):
            new = getattr(update, key)
            if new and (not record[key] or len(new) > len(record[key])):
                record[key] = new
        if update.carrier and (slot == "carrier" or not record["carrier"]):
            record["carrier"] = update.carrier
        old = record["mail"].get(slot)
        at = _iso(update.at)
        if not old or old["at"] <= at:
            record["mail"][slot] = {
                "at": at,
                "status": update.status,
                "planned_from": _iso(update.planned_from),
                "planned_to": _iso(update.planned_to),
                "exact": update.exact,
                "pickup_point": update.pickup_point,
                "pickup_until": _iso(update.pickup_until),
            }
        self._log(record, at, update.status, update.text)
        if update.status == DELIVERED:
            record["delivered_at"] = min(filter(None, (record["delivered_at"], at)))
        record["changed"] = max(record["changed"], at)
        return record

    def link_amazon(self) -> None:
        """Amazon-Bestellungen, die ein anderer Dienst bringt, nicht doppelt zählen."""
        for record in list(self.records.values()):
            if (
                record["carrier"] in (None, "amazon")
                or record["shop"]
                or not (record["sender"] or "").lower().startswith("amazon")
            ):
                continue
            seen = datetime.fromisoformat(record["first_seen"])
            fits = [
                r for r in self.records.values()
                if r["carrier"] == "amazon"
                and not r["tracks"]
                and not r["delivered_at"]
                and timedelta(days=-1)
                <= seen - datetime.fromisoformat(r["first_seen"])
                <= timedelta(days=10)
                and self._same_days(record, r)
            ]
            if len(fits) != 1:
                continue
            order = fits[0]
            if mail := order["mail"].pop("carrier", None):
                order["mail"]["shop"] = mail
            self._merge(record, order)
            record["shop"] = "amazon"

    def _same_days(self, one: Record, two: Record) -> bool:
        a, b = self._plan(one), self._plan(two)
        if not a[0] or not b[0]:
            return True
        return a[0].date() <= b[1].date() and b[0].date() <= a[1].date()

    # --- Quelle: Dienst-Integrationen ---

    def sync_live(self, parcels: Iterable[dict[str, Any]], ready: set[str], now: datetime) -> None:
        """Stand der Dienst-Integrationen übernehmen."""
        seen: set[str] = set()
        for parcel in parcels:
            barcode = normalize(str(parcel.get("barcode") or ""))
            raw = parcel.get("raw") or {}
            order, shipment = raw.get("order_id"), raw.get("shipment_id")
            if not barcode and not order:
                continue
            slug = parcel["slug"]
            known = [barcode, normalize(str(raw.get("tracking_id") or ""))]
            record = self.by_track(known)
            if record is None and order:
                hits = self._by_order(order, shipment)
                record = hits[0] if len(hits) == 1 else None
            status = parcel.get("status") or UNKNOWN
            if record is None:
                record = self._new(now, carrier=slug)
            if slug == "amazon" and record["carrier"] not in (None, "amazon"):
                # Der ausliefernde Dienst weiß mehr als der Shop.
                record["shop"] = record["shop"] or "amazon"
                if record["live"] and record["live"]["slug"] != "amazon":
                    seen.add(record["id"])
                    continue
            else:
                record["carrier"] = slug
            if barcode and not (slug == "amazon" and raw.get("barcode_source") == "shipment_key"):
                record["tracks"] = list(dict.fromkeys([*record["tracks"], barcode]))
            record["order"] = record["order"] or order
            record["shipment"] = record["shipment"] or shipment
            record["sender"] = record["sender"] or parcel.get("sender")
            record["contents"] = record["contents"] or parcel.get("contents")
            old = (record["live"] or {}).get("status")
            done_at = None
            if parcel.get("delivered") or status == DELIVERED:
                done_at = _iso(_dt(parcel.get("delivered_at"), self.tz)) or record["delivered_at"]
                if not done_at:
                    # Der Dienst nennt keinen Zeitpunkt. War das Paket beim ersten Blick schon
                    # zugestellt, ist die letzte Mail näher dran als "jetzt".
                    done_at = record["changed"] if old is None and record["mail"] else _iso(now)
            stops = parcel.get("stops")
            record["live"] = {
                "slug": slug,
                "label": parcel.get("carrier"),
                "status": status,
                "raw_status": parcel.get("raw_status"),
                "planned_from": parcel.get("planned_from"),
                "planned_to": parcel.get("planned_to"),
                "pickup_point": parcel.get("pickup_point"),
                "url": parcel.get("url"),
                "stops": stops,
                "stops_min": bool(parcel.get("stops_min")),
                "next_stop": bool(parcel.get("next_stop")),
                "driver": parcel.get("driver"),
            }
            if stops is not None:
                record["stops_max"] = max(record["stops_max"] or 0, stops)
            if parcel.get("history"):
                for step in parcel["history"]:
                    if at := _dt(step.get("timestamp"), self.tz):
                        self._log(record, _iso(at), step.get("status"), step.get("raw_status"))
            elif (
                old != status
                and status != UNKNOWN
                and (not record["history"] or record["history"][-1]["status"] != status)
            ):
                self._log(record, done_at or _iso(now), status, parcel.get("raw_status"))
            if old != status:
                record["changed"] = _iso(now)
            if done_at:
                record["delivered_at"] = done_at
            seen.add(record["id"])
        for record in list(self.records.values()):
            live = record["live"]
            if record["id"] in seen or not live or live["slug"] not in ready:
                continue
            record["live"] = None
            if not (record["mail"] or record["manual"] or record["delivered_at"] or record["hidden"]):
                self.records.pop(record["id"])

    @staticmethod
    def _log(record: Record, at: str, status: str | None, text: str | None) -> None:
        text = (text or "").strip()[:140]
        for step in record["history"]:
            if step["status"] == status and (step["at"] == at or step["text"] == text):
                return
        record["history"] = sorted(
            [*record["history"], {"at": at, "status": status, "text": text}],
            key=lambda h: datetime.fromisoformat(h["at"]).timestamp(),
        )[-25:]

    # --- Von Hand ---

    def add(self, track: str, carrier: str | None, name: str | None, now: datetime) -> Record:
        """Sendungsnummer von Hand eintragen."""
        number = normalize(track)
        record = self.by_track([number]) or self._new(now, tracks=[number])
        carrier = carrier or carrier_of(number)
        if carrier in SHOPS and not record["shop"]:
            record["shop"] = carrier
        record["carrier"] = record["carrier"] or carrier
        record.update(manual=True, hidden=False)
        if name:
            record["name"] = name.strip()[:120]
        return record

    # --- Auswertung ---

    def _plan(self, record: Record) -> tuple[datetime | None, datetime | None, bool]:
        mails = [record["mail"][s] for s in ("carrier", "shop") if s in record["mail"]]
        best: tuple[datetime | None, datetime | None, bool] = (None, None, False)
        for mail in mails:
            start, end = _dt(mail["planned_from"], self.tz), _dt(mail["planned_to"], self.tz)
            if start and end and (best[0] is None or (mail["exact"] and not best[2])):
                best = (start, end, mail["exact"])
        if live := record["live"]:
            start = _dt(live["planned_from"], self.tz)
            end = _dt(live["planned_to"], self.tz) or start
            if start and end:
                exact = end - start < timedelta(hours=12) and end > start
                same_day = best[0] and best[0].date() == start.date()
                # Eine Uhrzeit aus der Mail ist besser als ein bloßer Tag vom Dienst.
                if exact or not (best[2] and same_day):
                    best = (start, end, exact)
        return best

    def status(self, record: Record, now: datetime) -> str:
        """Der beste bekannte Stand."""
        if record["done"] or record["delivered_at"]:
            return DELIVERED
        live = record["live"]
        if live and live["status"] != UNKNOWN:
            return live["status"]
        mail = record["mail"].get("carrier") or record["mail"].get("shop")
        if not mail:
            return REGISTERED
        shop = record["mail"].get("shop")
        if (
            mail["status"] == IN_TRANSIT and shop and shop["status"] == OUT_FOR_DELIVERY
            and shop["at"] > mail["at"]
        ):
            mail = shop
        if mail["status"] == OUT_FOR_DELIVERY:
            # Ohne Zustellmail nicht tagelang "in Zustellung" behaupten.
            day = _dt(mail["planned_to"], self.tz) or _dt(mail["at"], self.tz)
            if day and day.date() < now.date():
                return IN_TRANSIT
        return mail["status"]

    def view(self, record: Record, now: datetime) -> dict[str, Any]:
        """Ein Paket so, wie Karte, Sensoren und Kalender es brauchen."""
        status = self.status(record, now)
        live = record["live"] or {}
        start, end, exact = (None, None, False) if status in NO_PLAN else self._plan(record)
        overdue = bool(end and end.date() < now.date())
        if overdue:
            start = end = None
            exact = False
        if status == OUT_FOR_DELIVERY and start is None:
            start = datetime.combine(now.date(), time(0), self.tz)
            end = datetime.combine(now.date(), time(23, 59, 59), self.tz)
        stops = live.get("stops") if status == OUT_FOR_DELIVERY else None
        pickup = next(
            (m for m in (record["mail"].get("carrier"), record["mail"].get("shop"))
             if m and m["status"] == AT_PICKUP), {},
        ) if status == AT_PICKUP else {}
        carrier = record["carrier"] or record["shop"]
        label, color, dot = CARRIERS.get(carrier or "", (live.get("label") or (carrier or "Paket").title(), "#9aa0a6", "⚪"))
        shop = record["shop"] if record["shop"] != carrier else None
        shop_name = CARRIERS[shop][0] if shop in CARRIERS else None
        sender = record["sender"] or shop_name
        track = record["tracks"][0] if record["tracks"] else None
        return {
            "id": record["id"],
            "carrier": carrier,
            "carrier_name": label,
            "color": color,
            "dot": dot,
            "shop": shop,
            "shop_name": shop_name,
            "title": record["name"] or record["contents"] or sender or f"{label}-Paket",
            "sender": sender,
            "tracking_number": track,
            "order": record["order"],
            "status": status,
            "status_text": live.get("raw_status"),
            "step": STEP.get(status, 2),
            "planned_from": _iso(start),
            "planned_to": _iso(end),
            "exact": exact,
            "today": bool(start and end and status not in NO_PLAN
                          and start.date() == end.date() == now.date()),
            "overdue": overdue,
            "stops": stops,
            "stops_min": bool(live.get("stops_min")) and stops is not None,
            "next_stop": stops is not None and (bool(live.get("next_stop")) or stops == 0),
            "progress": self._progress(record, status, stops, start, end, exact, now),
            "driver": live.get("driver") if status == OUT_FOR_DELIVERY else None,
            "pickup_point": live.get("pickup_point") or pickup.get("pickup_point"),
            "pickup_until": pickup.get("pickup_until"),
            "delivered_at": record["delivered_at"],
            "url": live.get("url") or tracking_url(carrier, track, record["order"], record["shipment"], record["shop"]),
            "history": record["history"],
            "manual": record["manual"],
            "live": bool(record["live"]),
        }

    @staticmethod
    def _progress(record, status, stops, start, end, exact, now) -> int:
        """Füllstand des Balkens in Prozent."""
        if status in (DELIVERED, AT_PICKUP):
            return 100
        if status != OUT_FOR_DELIVERY:
            return {REGISTERED: 12}.get(status, 40)
        if stops is not None and record["stops_max"]:
            return round(60 + 38 * (1 - stops / max(record["stops_max"], 1)))
        if exact and start and end and now > start:
            return round(75 + 20 * min(1, (now - start) / (end - start)))
        return 65

    def views(self, now: datetime) -> list[dict[str, Any]]:
        """Alle sichtbaren Pakete, das nächste zuerst."""
        found = [self.view(r, now) for r in self.records.values() if not r["hidden"]]
        far = "9999"

        def order(p: dict[str, Any]):
            if p["status"] == DELIVERED:
                return (3, "", "")
            if p["today"]:
                return (0, p["planned_from"], str(p["stops"] if p["stops"] is not None else 999).zfill(4))
            if p["status"] == AT_PICKUP:
                return (1, p["pickup_until"] or far, "")
            return (2, p["planned_to"] or far, p["planned_from"] or far)

        found.sort(key=order)
        done = [p for p in found if p["status"] == DELIVERED]
        done.sort(key=lambda p: p["delivered_at"] or "", reverse=True)
        return [p for p in found if p["status"] != DELIVERED] + done

    def cleanup(self, now: datetime) -> None:
        """Altes vergessen."""
        for record in list(self.records.values()):
            changed = datetime.fromisoformat(record["changed"])
            delivered = _dt(record["delivered_at"], self.tz)
            if delivered:
                gone = now - delivered > timedelta(days=HISTORY_DAYS)
            else:
                days = STALE_DAYS_SHOP if record["shop"] else STALE_DAYS
                gone = now - changed > timedelta(days=days) and not record["live"]
                mails = record["mail"].values()
                if not record["live"] and any(m["status"] == OUT_FOR_DELIVERY for m in mails):
                    # War in Zustellung, die Zustellmail blieb aus: nach fünf Tagen erledigt.
                    gone = gone or now - changed > timedelta(days=5)
                until = max((m["pickup_until"] or "" for m in mails), default="")
                if until and not record["live"] and self.status(record, now) == AT_PICKUP:
                    # Abholfrist vorbei: abgeholt oder auf dem Rückweg.
                    gone = gone or now.date() - date.fromisoformat(until) > timedelta(days=2)
            if gone:
                self.records.pop(record["id"], None)
