"""Sammelt alle Quellen ein und hält das Paketbuch aktuell."""

from __future__ import annotations

from datetime import timedelta
import logging
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import (
    CONF_HOST,
    CONF_PASSWORD,
    CONF_PORT,
    CONF_USERNAME,
    STATE_UNAVAILABLE,
    STATE_UNKNOWN,
)
from homeassistant.core import CALLBACK_TYPE, Event, HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.event import async_track_state_change_event
from homeassistant.helpers.storage import Store
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator
from homeassistant.util import dt as dt_util
from homeassistant.util.ssl import get_default_context

from .book import ParcelBook
from .const import (
    CONF_FOLDER,
    CONF_MAIL,
    DEFAULTS,
    DELIVERED,
    DOMAIN,
    HANDOVER_DOMAINS,
    OPT_DAYS,
    OPT_DELIVERED_DAYS,
    OPT_HANDOVER,
    OPT_INTERVAL,
    SOURCE_BUCKETS,
    SOURCE_DOMAINS,
)
from .mailbox import MailAuthError, MailConfig, MailError, fetch
from .parsers import parse_mail

_LOGGER = logging.getLogger(__name__)
type PaketConfigEntry = ConfigEntry[PaketCoordinator]

# Bei DHL findet das Kundenkonto Pakete selbst; erst danach einzeln nachfragen.
HANDOVER_DELAY = {"dhl": timedelta(hours=1)}
HANDOVER_RETRY = timedelta(hours=24)


def mail_config(data: dict[str, Any]) -> MailConfig:
    """Zugangsdaten aus dem Eintrag."""
    return MailConfig(
        data[CONF_HOST], int(data[CONF_PORT]), data[CONF_USERNAME],
        data[CONF_PASSWORD], data.get(CONF_FOLDER) or "INBOX",
    )


class PaketCoordinator(DataUpdateCoordinator[list[dict[str, Any]]]):
    """Paketbuch mit Speicher und Zeitplan."""

    config_entry: PaketConfigEntry

    def __init__(self, hass: HomeAssistant, entry: PaketConfigEntry) -> None:
        options = {**DEFAULTS, **entry.options}
        super().__init__(
            hass, _LOGGER, config_entry=entry, name=DOMAIN,
            update_interval=timedelta(minutes=options[OPT_INTERVAL]),
        )
        self.options = options
        self.book = ParcelBook(dt_util.get_default_time_zone())
        self.mail_error: str | None = None
        self.mail_checked: str | None = None
        self._store: Store[dict[str, Any]] = Store(hass, 1, f"{DOMAIN}.{entry.entry_id}", private=True)
        self._mail_state: dict[str, Any] = {}
        self._watched: set[str] = set()
        self._unwatch: CALLBACK_TYPE | None = None
        self._status: dict[str, str] | None = None

    async def async_load(self) -> None:
        """Gespeicherten Stand laden."""
        data = await self._store.async_load() or {}
        self.book = ParcelBook(dt_util.get_default_time_zone(), data.get("records", []))
        self._mail_state = data.get("mail", {})

    @callback
    def async_close(self) -> None:
        """Beobachtung beenden."""
        if self._unwatch:
            self._unwatch()
            self._unwatch = None

    async def async_forget(self) -> None:
        """Gespeicherte Daten löschen."""
        await self._store.async_remove()

    # --- Ablauf ---

    async def _async_update_data(self) -> list[dict[str, Any]]:
        await self._read_mail()
        self._read_sources()
        await self._hand_over()
        now = dt_util.now()
        self.book.cleanup(now)
        return self._publish()

    @callback
    def _publish(self) -> list[dict[str, Any]]:
        now = dt_util.now()
        views = self.book.views(now)
        self._announce(views)
        self._store.async_delay_save(
            lambda: {"records": list(self.book.records.values()), "mail": self._mail_state}, 5
        )
        return views

    @callback
    def async_push(self) -> None:
        """Nach einer Änderung sofort neu ausgeben."""
        self.async_set_updated_data(self._publish())

    def _announce(self, views: list[dict[str, Any]]) -> None:
        """Ereignis bei Statuswechsel, für eigene Automationen."""
        status = {v["id"]: v["status"] for v in views}
        if self._status is not None:
            for view in views:
                old = self._status.get(view["id"])
                if old != view["status"]:
                    self.hass.bus.async_fire(
                        f"{DOMAIN}_status_changed",
                        {
                            "old_status": old,
                            "new_status": view["status"],
                            **{k: view[k] for k in ("id", "carrier", "carrier_name", "title", "sender",
                                                    "tracking_number", "planned_from", "planned_to",
                                                    "stops", "pickup_point", "pickup_until")},
                        },
                    )
        self._status = status

    # --- Mails ---

    async def _read_mail(self) -> None:
        data = self.config_entry.data.get(CONF_MAIL)
        if not data:
            return
        # Anderes Postfach oder anderer Ordner: von vorn anfangen.
        key = f"{data[CONF_HOST]}|{data[CONF_USERNAME]}|{data.get(CONF_FOLDER)}"
        if self._mail_state.get("key") != key:
            self._mail_state = {"key": key}
        now = dt_util.now()
        since = (now - timedelta(days=self.options[OPT_DAYS])).date()
        try:
            mails, validity, last = await self.hass.async_add_executor_job(
                fetch, mail_config(data), get_default_context(), since,
                self._mail_state.get("validity"), self._mail_state.get("uid", 0),
            )
        except MailAuthError as err:
            if self.mail_error != "auth":
                _LOGGER.warning("Postfach: %s", err)
            self.mail_error = "auth"
            self.config_entry.async_start_reauth(self.hass)
            return
        except MailError as err:
            if self.mail_error != "connection":
                _LOGGER.warning("Postfach nicht lesbar: %s", err)
            self.mail_error = "connection"
            return
        if self.mail_error:
            _LOGGER.info("Postfach wieder lesbar")
        self.mail_error = None
        self.mail_checked = now.isoformat()
        tz = dt_util.get_default_time_zone()
        updates = await self.hass.async_add_executor_job(self._parse, mails, tz)
        for update in sorted(updates, key=lambda u: u.at):
            self.book.apply_mail(update)
        self.book.link_amazon()
        self._mail_state.update(validity=validity, uid=last)

    @staticmethod
    def _parse(mails, tz):
        updates = []
        for mail in mails:
            try:
                if update := parse_mail(mail, tz):
                    updates.append(update)
            except Exception:  # noqa: BLE001 - eine kaputte Mail darf die anderen nicht aufhalten
                _LOGGER.debug("Mail nicht auswertbar", exc_info=True)
        return updates

    # --- Dienst-Integrationen ---

    def _read_sources(self) -> None:
        registry = er.async_get(self.hass)
        parcels: list[dict[str, Any]] = []
        ready: dict[str, bool] = {}
        watched: set[str] = set()
        raw: dict[str, dict[str, Any]] = {}
        drivers = self._drivers(watched)
        for entry in list(registry.entities.values()):
            if entry.domain != "sensor" or entry.platform in (DOMAIN, "parcel_aggregator"):
                continue
            bucket = next((b for b in SOURCE_BUCKETS if entry.unique_id.endswith(b)), None)
            state = self.hass.states.get(entry.entity_id)
            attributes = state.attributes if state else {}
            if bucket is None:
                if attributes.get("barcode") and isinstance(attributes.get("raw"), dict):
                    raw[str(attributes["barcode"])] = attributes["raw"]
                    watched.add(entry.entity_id)
                continue
            if "outgoing" in bucket:
                continue
            slug = SOURCE_DOMAINS.get(entry.platform, entry.platform)
            if state is None or state.state in (STATE_UNAVAILABLE, STATE_UNKNOWN):
                if state is not None:
                    ready[slug] = False
                    watched.add(entry.entity_id)
                continue
            found = attributes.get("parcels")
            if not isinstance(found, list):
                continue
            watched.add(entry.entity_id)
            ready.setdefault(slug, True)
            parcels += [
                {**p, "slug": slug, "delivered": p.get("delivered") or bucket == "_delivered_parcels"}
                for p in found if isinstance(p, dict)
            ]
        for parcel in parcels:
            code = str(parcel.get("barcode") or "")
            parcel["raw"] = parcel.get("raw") if isinstance(parcel.get("raw"), dict) else raw.get(code, {})
            stops = parcel["raw"].get("stops_away")
            parcel["stops"] = stops if isinstance(stops, int) and stops >= 0 else None
            parcel["stops_min"] = parcel["raw"].get("stops_away_is_minimum")
            if driver := drivers.get(code):
                parcel["driver"] = driver["entity"]
                if driver["stops"] is not None:
                    # Der Fahrer wird öfter abgefragt als das Paket.
                    parcel.update(stops=driver["stops"], stops_min=driver["min"], next_stop=driver["next"])
        now = dt_util.now()
        self.book.sync_live(parcels, {s for s, ok in ready.items() if ok}, now)
        self.book.link_amazon()
        self._watch(watched)

    def _drivers(self, watched: set[str]) -> dict[str, dict[str, Any]]:
        found = {}
        for state in self.hass.states.async_all("device_tracker"):
            code = state.attributes.get("barcode")
            if not code or "stops_remaining" not in state.attributes:
                continue
            watched.add(state.entity_id)
            if state.state == STATE_UNAVAILABLE or state.attributes.get("latitude") is None:
                continue
            stops = state.attributes.get("stops_remaining")
            found[str(code)] = {
                "entity": state.entity_id,
                "stops": stops if isinstance(stops, int) else None,
                "min": bool(state.attributes.get("stops_remaining_is_minimum")),
                "next": bool(state.attributes.get("next_stop")),
            }
        return found

    @callback
    def _watch(self, entities: set[str]) -> None:
        if entities == self._watched:
            return
        self.async_close()
        self._watched = entities
        if entities:
            self._unwatch = async_track_state_change_event(self.hass, list(entities), self._source_changed)

    @callback
    def _source_changed(self, _event: Event) -> None:
        self._read_sources()
        self.async_push()

    async def _hand_over(self) -> None:
        """Sendungsnummern an die passende Dienst-Integration geben, damit sie live verfolgt werden."""
        if not self.options[OPT_HANDOVER]:
            return
        now = dt_util.now()
        for record in list(self.book.records.values()):
            domain = HANDOVER_DOMAINS.get(record["carrier"] or "")
            if not domain or not record["tracks"]:
                continue
            handed = record["handed"] or {}
            if self.book.status(record, now) == DELIVERED or record["hidden"]:
                # Aufräumen, sonst fragt der Dienst zugestellte Pakete ewig weiter ab.
                done = dt_util.parse_datetime(record["delivered_at"] or "") or now
                wait = timedelta(0) if record["hidden"] else timedelta(days=3)
                if handed.get("ok") and now - done >= wait:
                    await self._call(domain, "untrack_parcel", record["tracks"][0])
                    record["handed"] = None
                continue
            if record["live"] or handed.get("ok"):
                continue
            first = dt_util.parse_datetime(record["first_seen"]) or now
            tried = dt_util.parse_datetime(handed.get("at", ""))
            if now - first < HANDOVER_DELAY.get(domain, timedelta(0)) or (
                tried and now - tried < HANDOVER_RETRY
            ):
                continue
            if not self.hass.services.has_service(domain, "track_parcel"):
                continue
            ok = await self._call(domain, "track_parcel", record["tracks"][0])
            record["handed"] = {"ok": ok, "at": now.isoformat()}

    async def _call(self, domain: str, service: str, track: str) -> bool:
        if not self.hass.services.has_service(domain, service):
            return False
        try:
            await self.hass.services.async_call(domain, service, {"tracking_code": track}, blocking=True)
        except (HomeAssistantError, ValueError) as err:
            _LOGGER.debug("%s.%s abgelehnt: %s", domain, service, err)
            return False
        except Exception:  # noqa: BLE001 - fremde Integration
            _LOGGER.debug("%s.%s fehlgeschlagen", domain, service, exc_info=True)
            return False
        return True

    # --- Ausgabe ---

    @property
    def open(self) -> list[dict[str, Any]]:
        """Nicht zugestellte Pakete."""
        return [p for p in self.data or [] if p["status"] != DELIVERED]

    @property
    def shown(self) -> list[dict[str, Any]]:
        """Offene und gerade erst zugestellte Pakete."""
        limit = dt_util.now() - timedelta(days=self.options[OPT_DELIVERED_DAYS])
        return [
            p for p in self.data or []
            if p["status"] != DELIVERED
            or ((at := dt_util.parse_datetime(p["delivered_at"] or "")) and at >= limit)
        ]
