"""Eigener Kalender mit allen Lieferungen."""

from __future__ import annotations

from datetime import date, datetime, timedelta
from typing import Any

from homeassistant.components.calendar import CalendarEntity, CalendarEvent
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.util import dt as dt_util

from .const import AT_PICKUP, DELIVERED
from .coordinator import PaketConfigEntry
from .entity import PaketEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: PaketConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    """Kalender anlegen."""
    async_add_entities([ParcelCalendar(entry.runtime_data, "deliveries")])


def to_event(parcel: dict[str, Any], today: date) -> CalendarEvent | None:
    """Paket als Termin. Kalendertitel können kein Bild, deshalb der Farbpunkt des Dienstes."""
    title = f"{parcel['dot']} {parcel['carrier_name']}: {parcel['title']}"
    start = dt_util.parse_datetime(parcel["planned_from"] or "")
    end = dt_util.parse_datetime(parcel["planned_to"] or "")
    begin: date | datetime
    finish: date | datetime
    if parcel["status"] == DELIVERED:
        at = dt_util.parse_datetime(parcel["delivered_at"] or "")
        if at is None:
            return None
        begin = dt_util.as_local(at)
        finish = begin + timedelta(minutes=30)
        title = f"{title} ✓"
    elif parcel["status"] == AT_PICKUP:
        begin = today
        last = date.fromisoformat(parcel["pickup_until"]) if parcel["pickup_until"] else today
        finish = max(last, today) + timedelta(days=1)
        title = f"{title} (abholen)"
    elif start is None or end is None:
        return None
    elif parcel["exact"]:
        begin, finish = dt_util.as_local(start), dt_util.as_local(end)
    else:
        begin = dt_util.as_local(start).date()
        finish = dt_util.as_local(end).date() + timedelta(days=1)
    details = [
        parcel["sender"] and f"Von: {parcel['sender']}",
        parcel["tracking_number"] and f"Sendungsnummer: {parcel['tracking_number']}",
        parcel["stops"] is not None and f"Noch {parcel['stops']} Stopps",
        parcel["url"],
    ]
    return CalendarEvent(
        start=begin,
        end=finish,
        summary=title,
        description="\n".join(d for d in details if d),
        location=parcel["pickup_point"],
        uid=parcel["id"],
    )


def _moment(value: date | datetime) -> datetime:
    return value if isinstance(value, datetime) else dt_util.start_of_local_day(value)


class ParcelCalendar(PaketEntity, CalendarEntity):
    """Kalender Pakete."""

    def _events(self) -> list[CalendarEvent]:
        today = dt_util.now().date()
        found = [to_event(p, today) for p in self.coordinator.data or []]
        return sorted((e for e in found if e), key=lambda e: _moment(e.start))

    @property
    def event(self) -> CalendarEvent | None:
        now = dt_util.now()
        return next((e for e in self._events() if _moment(e.end) > now and "✓" not in e.summary), None)

    async def async_get_events(
        self, hass: HomeAssistant, start_date: datetime, end_date: datetime
    ) -> list[CalendarEvent]:
        return [e for e in self._events() if _moment(e.end) > start_date and _moment(e.start) < end_date]
