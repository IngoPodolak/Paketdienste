"""Versandmails lesen. Kennt Home Assistant nicht und ist deshalb einzeln testbar.

Links aus Mails werden nie übernommen: Links zur Sendungsverfolgung baut
``tracking_url`` selbst, damit eine gefälschte Mail keinen Link einschleusen kann.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime, time, timedelta, tzinfo
from email.message import EmailMessage
from email.utils import parseaddr, parsedate_to_datetime
from html.parser import HTMLParser
import re
from urllib.parse import quote, unquote

from .const import (
    AT_PICKUP,
    DELIVERED,
    IN_TRANSIT,
    OUT_FOR_DELIVERY,
    PROBLEM,
    REGISTERED,
    RETURNING,
)

# Absender-Domain -> Dienst oder Shop
SENDERS = {
    "amazon.de": "amazon",
    "dhl.de": "dhl",
    "dpd.de": "dpd",
    "gls-pakete.de": "gls",
    "myhermes.de": "hermes",
    "ups.com": "ups",
    "fedex.com": "fedex",
    "aliexpress.com": "aliexpress",
    "temu.com": "temu",
    "banggood.com": "banggood",
    "joybuy.com": "joybuy",
}
SHOPS = {"aliexpress", "temu", "banggood", "joybuy"}


@dataclass
class Update:
    """Was eine Mail über ein Paket sagt."""

    source: str
    carrier: str | None
    status: str
    at: datetime
    tracks: list[str] = field(default_factory=list)
    order: str | None = None
    shipment: str | None = None
    shop: str | None = None
    sender: str | None = None
    contents: str | None = None
    planned_from: datetime | None = None
    planned_to: datetime | None = None
    exact: bool = False
    pickup_point: str | None = None
    pickup_until: date | None = None
    text: str = ""


class _Text(HTMLParser):
    BLOCK = {"br", "p", "div", "tr", "td", "th", "table", "li", "h1", "h2", "h3", "h4"}
    SKIP = {"style", "script", "head", "title"}

    def __init__(self) -> None:
        super().__init__()
        self.out: list[str] = []
        self.links: list[str] = []
        self._skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in self.SKIP:
            self._skip += 1
        elif tag in self.BLOCK:
            self.out.append("\n")
        if tag == "a" and (href := dict(attrs).get("href")):
            self.links.append(href)

    def handle_endtag(self, tag):
        if tag in self.SKIP:
            self._skip = max(0, self._skip - 1)

    def handle_data(self, data):
        if not self._skip:
            self.out.append(re.sub(r"\s+", " ", data))


_INVISIBLE = re.compile(r"[\u200b-\u200f\u202a-\u202e\u2066-\u2069\u034f\u00ad\ufeff]")


def html_to_lines(html: str) -> tuple[list[str], list[str]]:
    """Sichtbare Zeilen und Linkziele."""
    parser = _Text()
    parser.feed(html)
    text = _INVISIBLE.sub("", "".join(parser.out))
    lines = [re.sub(r"\s+", " ", line).strip() for line in text.split("\n")]
    return [line for line in lines if line], parser.links


def _body(msg: EmailMessage) -> tuple[list[str], list[str]]:
    part = msg.get_body(preferencelist=("html", "plain"))
    if part is None:
        return [], []
    try:
        content = part.get_content()
    except (LookupError, ValueError):
        content = (part.get_payload(decode=True) or b"").decode("utf-8", "replace")
    if part.get_content_type() == "text/html":
        return html_to_lines(content)
    lines = [re.sub(r"\s+", " ", _INVISIBLE.sub("", x)).strip() for x in content.splitlines()]
    return [line for line in lines if line], re.findall(r"https?://\S+", content)


MONTHS = {
    m: i
    for i, names in enumerate(
        (
            "januar jan",
            "februar feb",
            "märz mär mrz",
            "april apr",
            "mai",
            "juni jun",
            "juli jul",
            "august aug",
            "september sep sept",
            "oktober okt",
            "november nov",
            "dezember dez",
        ),
        1,
    )
    for m in names.split()
}
WEEKDAYS = ("montag", "dienstag", "mittwoch", "donnerstag", "freitag", "samstag", "sonntag")
_TIMES = re.compile(r"\b(\d{1,2}:\d{2})\s*(?:Uhr)?\s*(?:-|–|—|und|bis)\s*(\d{1,2}:\d{2})\b")
_DATE = re.compile(
    r"\b(?P<iso>\d{4}-\d{2}-\d{2})\b"
    r"|\b(?P<d>\d{1,2})[./](?P<m>\d{1,2})(?:[./](?P<y>\d{4}|\d{2}))?(?![\d:])"
    r"|\b(?P<dn>\d{1,2})\.?\s+(?P<mn>[A-Za-zä]{3,9})\b\.?(?:\s+(?P<yn>\d{4}))?"
    r"|\b(?P<rel>heute|übermorgen|morgen)\b"
    r"|\b(?P<wd>montag|dienstag|mittwoch|donnerstag|freitag|samstag|sonntag)\b",
    re.IGNORECASE,
)


def _guess_year(day: int, month: int, ref: date) -> date | None:
    options = []
    for year in (ref.year - 1, ref.year, ref.year + 1):
        try:
            options.append(date(year, month, day))
        except ValueError:
            continue
    return min(options, key=lambda d: abs((d - ref).days), default=None)


def find_dates(text: str, ref: date) -> list[date]:
    """Alle Tage in einem kurzen Textstück, der Reihe nach."""
    found: list[date] = []
    pending: date | None = None
    for hit in _DATE.finditer(text):
        day: date | None = None
        try:
            if hit["iso"]:
                day = date.fromisoformat(hit["iso"])
            elif hit["d"]:
                if hit["y"]:
                    year = int(hit["y"]) + (2000 if len(hit["y"]) == 2 else 0)
                    day = date(year, int(hit["m"]), int(hit["d"]))
                else:
                    day = _guess_year(int(hit["d"]), int(hit["m"]), ref)
            elif hit["dn"]:
                month = MONTHS.get(hit["mn"].lower())
                if month and hit["yn"]:
                    day = date(int(hit["yn"]), month, int(hit["dn"]))
                elif month:
                    day = _guess_year(int(hit["dn"]), month, ref)
            elif hit["rel"]:
                offset = {"heute": 0, "morgen": 1, "übermorgen": 2}[hit["rel"].lower()]
                day = ref + timedelta(days=offset)
            else:
                # Ein Wochentag zählt nur, wenn kein Datum dahinter steht.
                ahead = (WEEKDAYS.index(hit["wd"].lower()) - ref.weekday()) % 7
                pending = ref + timedelta(days=ahead)
                continue
        except ValueError:
            continue
        if day:
            pending = None
            found.append(day)
    if not found and pending:
        found.append(pending)
    return found


def find_window(
    text: str, ref: date, tz: tzinfo
) -> tuple[datetime | None, datetime | None, bool]:
    """Zeitfenster aus einem Textstück: von, bis, mit Uhrzeit."""
    times = _TIMES.search(text)
    rest = text[: times.start()] + " " + text[times.end() :] if times else text
    days = find_dates(rest, ref)
    if not days:
        return None, None, False
    if times:
        try:
            start, end = (time.fromisoformat(t.zfill(5)) for t in times.groups())
        except ValueError:
            times = None
        else:
            begin = datetime.combine(days[0], start, tz)
            finish = datetime.combine(days[0], end, tz)
            if finish <= begin:
                finish += timedelta(days=1)
            return begin, finish, True
    last = days[1] if len(days) > 1 and days[1] >= days[0] else days[0]
    return (
        datetime.combine(days[0], time(0), tz),
        datetime.combine(last, time(23, 59, 59), tz),
        False,
    )


def _workdays(ref: date, count: int) -> date:
    day = ref
    while count > 0:
        day += timedelta(days=1)
        if day.weekday() < 6:
            count -= 1
    return day


def _window_in_workdays(text: str, ref: date, tz: tzinfo):
    hit = re.search(r"(\d+)\s*(?:-|–|bis)\s*(\d+)\s*Werktage", text)
    if not hit:
        return None, None
    first, last = (_workdays(ref, int(x)) for x in hit.groups())
    return datetime.combine(first, time(0), tz), datetime.combine(last, time(23, 59, 59), tz)


def _after(lines: list[str], label: str, skip: int = 0) -> str | None:
    """Die Zeile nach einer Beschriftung."""
    for i, line in enumerate(lines):
        if re.fullmatch(label, line, re.IGNORECASE):
            target = i + 1 + skip
            return lines[target] if target < len(lines) else None
    return None


def _first(pattern: str, text: str, flags: int = re.IGNORECASE) -> str | None:
    hit = re.search(pattern, text, flags)
    return hit.group(1).strip() if hit else None


def _clean(name: str | None, limit: int = 120) -> str | None:
    if not name:
        return None
    words = re.sub(r"\s+", " ", name).strip(" .,:„“\"")
    # DHL schreibt den Absender gern doppelt: "Shop GmbH Shop GmbH"
    half = len(words) // 2
    if len(words) > 5 and words[:half] == words[half + 1 :]:
        words = words[:half]
    return words[:limit] or None


def normalize(track: str) -> str:
    """Sendungsnummer in Vergleichsform."""
    return re.sub(r"[^A-Z0-9]", "", track.upper())


def carrier_of(track: str) -> str | None:
    """Den Dienst an der Form der Nummer erkennen, nur wenn sie eindeutig ist."""
    number = normalize(track)
    for pattern, carrier in (
        (r"1Z[A-Z0-9]{16}", "ups"),
        (r"0034\d{16}|JJD\d{10,22}|JVGL\d+|[A-Z]{2}\d{9}DE", "dhl"),
        (r"H\d{19}", "hermes"),
        (r"JDW\d{8,14}", "joybuy"),
        (r"0\d{13}", "dpd"),
        (r"\d{11}", "gls"),
    ):
        if re.fullmatch(pattern, number):
            return carrier
    return None


def tracking_url(carrier: str | None, track: str | None, order: str | None = None,
                 shipment: str | None = None, shop: str | None = None) -> str | None:
    """Link zur Sendungsverfolgung des Dienstes."""
    number = quote(track or "", safe="")
    if number:
        base = {
            "dhl": "https://www.dhl.de/de/privatkunden/pakete-empfangen/verfolgen.html?piececode=",
            "dpd": "https://tracking.dpd.de/status/de_DE/parcel/",
            "gls": "https://gls-group.eu/DE/de/paketverfolgung?match=",
            "hermes": "https://www.myhermes.de/empfangen/sendungsverfolgung/sendungsinformation/#",
            "ups": "https://www.ups.com/track?loc=de_DE&tracknum=",
            "fedex": "https://www.fedex.com/fedextrack/?trknbr=",
        }.get(carrier or "")
        if base:
            return base + number
    if order and carrier == "amazon":
        url = f"https://www.amazon.de/progress-tracker/package?orderId={quote(order, safe='')}"
        return url + (f"&shipmentId={quote(shipment, safe='')}" if shipment else "")
    if order and shop == "aliexpress":
        return f"https://www.aliexpress.com/p/tracking/index.html?tradeOrderId={quote(order, safe='')}"
    return {
        "temu": "https://www.temu.com/bgt_orders.html",
        "banggood": "https://www.banggood.com/index.php?com=account&t=ordersList",
        "joybuy": "https://www.joybuy.de/",
        "aliexpress": "https://www.aliexpress.com/p/order/index.html",
    }.get(shop or "")


# --- Je Absender eine Funktion. Jede gibt None zurück, wenn die Mail kein Paket meldet. ---


def _amazon(u: Update, subject: str, lines: list[str], links: list[str], tz: tzinfo):
    text = "\n".join(lines)
    status = None
    for pattern, value in (
        (r"^(?:Zugestellt|Geliefert)\b", DELIVERED),
        (r"^In Zustellung\b", OUT_FOR_DELIVERY),
        (r"^Vers(?:endet|andt)\b", IN_TRANSIT),
        (r"zur Abholung bereit", AT_PICKUP),
        (r"^Zustellversuch|verspätet|verzögert", PROBLEM),
    ):
        if re.search(pattern, subject, re.IGNORECASE):
            status = value
            break
    if status is None:
        return None
    u.status = status
    u.order = _first(r"Bestellnr\.?\s*(\d{3}-\d{7}-\d{7})", text) or _first(
        r"orderId=(\d{3}-\d{7}-\d{7})", unquote(" ".join(links))
    )
    u.shipment = _first(r"shipmentId=([A-Za-z0-9]+)", unquote(unquote(" ".join(links))))
    if not u.order:
        return None
    u.contents = _amazon_contents(subject, lines)
    if line := next((x for x in lines if re.match(r"(?:Neue )?Zustellung\b.*\d|Zustellung:? (?:heute|morgen)", x, re.I)), None):
        u.planned_from, u.planned_to, u.exact = find_window(line, u.at.date(), tz)
    if status == AT_PICKUP:
        u.pickup_point = _clean(_first(r"bereit:\s*(.+?)(?:\s+Abholung (?:am|bis)|$)", subject), 90)
        # Bis wann, steht auf amazon.de; der Abholcode bleibt bewusst in der Mail.
        u.planned_from = u.planned_to = None
        if until := next((x for x in lines if re.match(r"Abholung (?:am|bis)", x)), None):
            days = find_dates(until, u.at.date())
            u.pickup_until = days[-1] if days else None
    return u


def _amazon_contents(subject: str, lines: list[str]) -> str | None:
    full = None
    for i, line in enumerate(lines):
        if re.match(r"(?:Verkauf durch|Zustand:|Menge:)", line) and i:
            full = lines[i - 1]
            break
    short = _first(r"[„\"“](.+?)(?:\.\.\.)?[“\"”]", subject)
    more = _first(r"und (\d+) (?:weiterer?|mehr)", subject)
    name = _clean(full or short)
    if name and re.match(r"(?:Lieferung verfolgen|Menge|Bestellnr)", name):
        name = _clean(short)
    return f"{name} (+{more})" if name and more else name


def _dhl(u: Update, subject: str, lines: list[str], links: list[str], tz: tzinfo):
    text = "\n".join(lines)
    track = _after(lines, r"Ihre Sendungsnummer") or _first(
        r"piececode=([A-Z0-9]+)", " ".join(links)
    )
    if not track or not re.fullmatch(r"[A-Z0-9 ]{8,40}", track):
        return None
    u.tracks = [normalize(track)]
    for pattern, value in (
        (r"zurück an den Absender|geht zurück|Rücksendung", RETURNING),
        (r"abhol(?:bereit|en)|liegt in (?:der|Ihrer) (?:Filiale|Packstation)", AT_PICKUP),
        (r"liegt am gewünschten|zugestellt|angekommen|Nachbar", DELIVERED),
        (r"kommt heute|Live", OUT_FOR_DELIVERY),
        (r"unterwegs|verzögert|kommt|Zustell", IN_TRANSIT),
    ):
        if re.search(pattern, subject, re.IGNORECASE):
            u.status = value
            break
    else:
        return None
    u.sender = _clean(_first(r"^Ihre?\s+(.+?)\s+(?:Sendung|Paket)\b", subject))
    if u.status in (IN_TRANSIT, OUT_FOR_DELIVERY):
        start = re.search(r"wird Ihnen|voraussichtlich|Zustelltag ist", text)
        if start:
            u.planned_from, u.planned_to, u.exact = find_window(
                text[start.start() : start.start() + 170], u.at.date(), tz
            )
    if u.status == AT_PICKUP:
        u.pickup_point = _clean(_first(r"((?:Packstation|Postfiliale|Filiale|DHL Paketshop)[^\n]{0,60})", text))
    return u


def _dpd(u: Update, subject: str, lines: list[str], links: list[str], tz: tzinfo):
    text = "\n".join(lines)
    track = _after(lines, r"Versender & Paketnummer:?", 1)
    if not track or not re.fullmatch(r"\d{10,16}[A-Z0-9]?", track.replace(" ", "")):
        track = _first(r"\b(\d{14})\b", text)
    if not track:
        return None
    u.tracks = [normalize(track)]
    u.sender = _clean(_after(lines, r"Versender & Paketnummer:?"))
    if re.search(r"Paketshop.*(?:abhol|bereit)|abholbereit", subject, re.I):
        u.status = AT_PICKUP
    elif re.search(r"ist da|Abstellung .*erfolgt|zugestellt", subject, re.I):
        u.status = DELIVERED
    elif re.search(r"Zwischen \d|kommt heute", subject + text[:200], re.I):
        u.status = OUT_FOR_DELIVERY
        hit = re.search(r"kommt heute[^\n]*", text)
        u.planned_from, u.planned_to, u.exact = find_window(
            hit.group(0) if hit else "heute " + subject, u.at.date(), tz
        )
    elif re.search(r"Bald ist|unterwegs|kommt", subject, re.I):
        u.status = IN_TRANSIT
        u.planned_from, u.planned_to = _window_in_workdays(text, u.at.date(), tz)
    else:
        return None
    return u


def _gls(u: Update, subject: str, lines: list[str], links: list[str], tz: tzinfo):
    text = "\n".join(lines)
    track = _after(lines, r"Sendungsnummer") or _first(r"Nummer\s+(\d{11,14})\b", text)
    track = _first(r"^([A-Z0-9]{8,14})\b", track or "", 0)
    if not track:
        return None
    u.tracks = [normalize(track)]
    u.sender = _clean(_after(lines, r"Versender"))
    if re.search(r"abgeholt werden|abholbereit|Paketshop|PaketShop", subject):
        u.status = AT_PICKUP
        u.pickup_point = _clean(_after(lines, r"Zugestellt an einen GLS Paketshop"))
        if hit := re.search(r"abholen (vor|bis)\s+([^\n]+)", text, re.I):
            if days := find_dates(hit.group(2), u.at.date()):
                # "vor Donnerstag" heißt: Mittwoch ist der letzte Tag.
                u.pickup_until = days[0] - timedelta(days=1 if hit.group(1).lower() == "vor" else 0)
    elif re.search(r"erfolgreich zugestellt", subject):
        u.status = DELIVERED
    elif re.search(r"kommt heute|Ort abgestellt", subject):
        u.status = OUT_FOR_DELIVERY
        u.planned_from, u.planned_to, u.exact = find_window("heute", u.at.date(), tz)
    elif re.search(r"in wenigen Tagen|Deutschland erreicht|verspätet", subject):
        u.status = IN_TRANSIT
        if "Voraussichtliche Lieferung" in text:
            chunk = text.split("Voraussichtliche Lieferung", 1)[1][:60]
            u.planned_from, u.planned_to = _window_in_workdays(chunk, u.at.date(), tz)
            if u.planned_from is None:
                u.planned_from, u.planned_to, u.exact = find_window(chunk, u.at.date(), tz)
    else:
        return None
    return u


def _hermes(u: Update, subject: str, lines: list[str], links: list[str], tz: tzinfo):
    text = "\n".join(lines)
    track = _first(r"Sendungsnummer\s+(H?\d{14,20})\b", text)
    if not track:
        return None
    u.tracks = [normalize(track)]
    u.sender = _clean(_first(r"Sendung von (.+?) (?:ist|wurde|wird)\b", subject + "\n" + text))
    if re.search(r"PaketShop.*(?:bereit|abhol)|abholbereit|liegt .*PaketShop", subject, re.I):
        u.status = AT_PICKUP
        return u
    if re.search(r"Erfolgreiche|zugestellt|abgelegt|abgegeben", subject, re.I):
        u.status = DELIVERED
        return u
    if not re.search(r"kommt|auf dem Weg|unterwegs|Zeitfenster", subject, re.I):
        return None
    u.status = OUT_FOR_DELIVERY if "heute" in subject else IN_TRANSIT
    if "Voraussichtliche Zustellung am" in text:
        chunk = text.split("Voraussichtliche Zustellung am", 1)[1][:90]
        u.planned_from, u.planned_to, u.exact = find_window(chunk, u.at.date(), tz)
    return u


def _ups(u: Update, subject: str, lines: list[str], links: list[str], tz: tzinfo):
    text = "\n".join(lines)
    track = _first(r"\b(1Z[A-Z0-9]{16})\b", text + " " + " ".join(links), 0)
    if not track:
        return None
    u.tracks = [track]
    u.sender = _clean(_first(r"wir Ihr (.+?) Paket", text) or _after(lines, r"Von"))
    if re.search(r"zugestellt", subject, re.I):
        u.status = DELIVERED
    elif re.search(r"Abholung bereit|Access Point", subject, re.I):
        u.status = AT_PICKUP
    elif re.search(r"heute|in Zustellung", subject, re.I):
        u.status = OUT_FOR_DELIVERY
    elif re.search(r"morgen|terminiert|unterwegs|Versand|Update", subject, re.I):
        u.status = IN_TRANSIT
    else:
        return None
    if u.status in (IN_TRANSIT, OUT_FOR_DELIVERY) and "Geschätzte Zustellung" in text:
        chunk = text.split("Geschätzte Zustellung", 1)[1][:80]
        u.planned_from, u.planned_to, u.exact = find_window(chunk, u.at.date(), tz)
    return u


def _fedex(u: Update, subject: str, lines: list[str], links: list[str], tz: tzinfo):
    text = "\n".join(lines)
    hermes = _first(r"\b(H\d{19})\b", text)
    own = _first(r"\b(\d{12})\b", subject + "\n" + text)
    if not own:
        return None
    # Das letzte Stück übernimmt oft Hermes; dann ist dessen Nummer die führende.
    u.tracks = [x for x in (hermes, own) if x]
    u.carrier = "hermes" if hermes else "fedex"
    u.sender = _clean(_after(lines, r"ABSENDER"))
    if re.search(r"geliefert\. ", subject) or re.search(r"wurde (?:geliefert|zugestellt)", text):
        u.status = DELIVERED
    elif re.search(r"heute|in Zustellung", subject, re.I):
        u.status = OUT_FOR_DELIVERY
    else:
        u.status = IN_TRANSIT
    return u


def _aliexpress(u: Update, subject: str, lines: list[str], links: list[str], tz: tzinfo):
    text = "\n".join(lines)
    track = _first(r"Paket\s+([A-Z0-9]{10,30})\s", subject + " ")
    u.order = _first(r"Bestellung\s+(\d{12,20})", subject + "\n" + text) or _first(
        r"(?:tradeOrderId|o_ids)=(\d{12,20})", unquote(" ".join(links))
    )
    if track:
        u.tracks = [normalize(track)]
        u.carrier = carrier_of(track)
    if not track and not u.order:
        return None
    if re.search(r"wurde zugestellt|geliefert", subject, re.I):
        u.status = DELIVERED
    elif re.search(r"versandt|abgeholt|wird zugestellt|Zoll|unterwegs", subject, re.I):
        # "wird zugestellt" kommt bei AliExpress oft schon am Vortag.
        u.status = IN_TRANSIT
    else:
        return None
    item = _after([x for x in lines if x != "."], r"Paketinfos")
    u.contents = _clean(item)
    return u


def _temu(u: Update, subject: str, lines: list[str], links: list[str], tz: tzinfo):
    text = "\n".join(lines)
    u.order = _first(r"(PO-\d{3}-\d{10,24})", subject + "\n" + text)
    hit = re.search(r"Die ([A-Za-z ]{2,20}?)(?: Paket)? Sendungsnummer ist ([A-Z0-9]{8,30})", text)
    track = hit.group(2) if hit else _first(r"^(0034\d{16}|H\d{19}|\d{11}|\d{14})$", text, re.M)
    if not u.order and not track:
        return None
    if track:
        u.tracks = [normalize(track)]
        named = hit.group(1).split()[0].lower() if hit else ""
        u.carrier = named if named in SENDERS.values() else carrier_of(track)
    if re.search(r"wurde zugestellt", subject, re.I):
        u.status = DELIVERED
    elif re.search(r"Auslieferung|Zustellung", subject, re.I):
        u.status = OUT_FOR_DELIVERY
    elif re.search(r"versandt|übergeben|Zoll|unterwegs", subject, re.I):
        u.status = IN_TRANSIT
    else:
        return None
    return u


def _banggood(u: Update, subject: str, lines: list[str], links: list[str], tz: tzinfo):
    text = "\n".join(lines)
    u.order = _first(r"Bestellung\s+(\d{7,12})", subject + "\n" + text)
    if not u.order or not re.search(r"versendet|versandt|zugestellt", subject, re.I):
        return None
    u.status = DELIVERED if re.search(r"zugestellt", subject, re.I) else IN_TRANSIT
    if hit := re.search(r"voraussichtliche Ankunftszeit[^\n]{0,20}?(\d{4}-\d{2}-\d{2})", text):
        u.planned_from, u.planned_to, u.exact = find_window(hit.group(1), u.at.date(), tz)
    for i, line in enumerate(lines):
        if re.match(r"Gesamt:", line) and i + 1 < len(lines):
            u.contents = _clean(lines[i + 1])
            break
    return u


def _joybuy(u: Update, subject: str, lines: list[str], links: list[str], tz: tzinfo):
    text = "\n".join(lines)
    track = _first(r"Sendungsnummer:?\s*([A-Z0-9]{8,30})", text)
    u.order = _first(r"Bestellnummer:?\s*([A-Z]{0,3}\d{12,30})", text)
    if re.search(r"abgeschlossen", subject) or "erfolgreich geliefert" in text:
        u.status = DELIVERED
        return u if u.order else None
    if "unterwegs" not in text[:300] or not track:
        return None
    u.tracks = [normalize(track)]
    u.carrier = carrier_of(track)
    u.status = IN_TRANSIT
    if "Voraussichtliche Lieferzeit" in text:
        chunk = text.split("Voraussichtliche Lieferzeit", 1)[1][:50]
        u.planned_from, u.planned_to, u.exact = find_window(chunk, u.at.date(), tz)
        if u.planned_from and u.planned_from.date() == u.at.date():
            u.status = OUT_FOR_DELIVERY
    return u


_PARSERS = {
    "amazon": _amazon,
    "dhl": _dhl,
    "dpd": _dpd,
    "gls": _gls,
    "hermes": _hermes,
    "ups": _ups,
    "fedex": _fedex,
    "aliexpress": _aliexpress,
    "temu": _temu,
    "banggood": _banggood,
    "joybuy": _joybuy,
}


def source_of(address: str) -> str | None:
    """Dienst zur Absenderadresse; nur echte Domains und ihre Unterdomains."""
    host = address.rpartition("@")[2].lower().strip(" >")
    for domain, slug in SENDERS.items():
        if host == domain or host.endswith("." + domain):
            return slug
    return None


def parse_mail(msg: EmailMessage, tz: tzinfo) -> Update | None:
    """Eine Mail auswerten."""
    source = source_of(parseaddr(str(msg.get("From", "")))[1])
    if not source:
        return None
    try:
        at = parsedate_to_datetime(str(msg.get("Date"))).astimezone(tz)
    except (TypeError, ValueError):
        return None
    subject = re.sub(r"\s+", " ", _INVISIBLE.sub("", str(msg.get("Subject", "")))).strip()
    lines, links = _body(msg)
    is_shop = source in SHOPS
    update = Update(
        source=source,
        carrier=None if is_shop else source,
        shop=source if is_shop else None,
        status=REGISTERED,
        at=at,
        text=re.sub(r"[^\w\s.,:;„“\"()/&–-]", "", subject).strip()[:140],
    )
    result = _PARSERS[source](update, subject, lines, links, tz)
    if result and not (result.tracks or result.order):
        return None
    return result
