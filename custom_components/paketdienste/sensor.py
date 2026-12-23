"""Sensoren."""

from __future__ import annotations

from typing import Any

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity, SensorStateClass
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.util import dt as dt_util

from .const import AT_PICKUP, OPT_HANDOVER
from .coordinator import PaketConfigEntry
from .entity import PaketEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: PaketConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    """Sensoren anlegen."""
    c = entry.runtime_data
    async_add_entities(
        [
            ParcelsSensor(c, "parcels"),
            CountSensor(c, "today", lambda p: p["today"]),
            CountSensor(c, "pickup", lambda p: p["status"] == AT_PICKUP),
            NextSensor(c, "next_delivery"),
            StopsSensor(c, "stops"),
        ]
    )


def _unit(hass: HomeAssistant, german: str, english: str) -> str:
    """Übersetzte Einheiten nimmt Home Assistant immer aus dem Englischen."""
    return german if hass.config.language.startswith("de") else english


class ParcelsSensor(PaketEntity, SensorEntity):
    """Anzahl offener Pakete, mit allen Einzelheiten für die Karte."""

    _attr_state_class = SensorStateClass.MEASUREMENT
    _unrecorded_attributes = frozenset({"parcels", "mail_error", "mail_checked", "paketdienste"})

    @property
    def native_unit_of_measurement(self) -> str:
        return _unit(self.hass, "Pakete", "parcels")

    @property
    def native_value(self) -> int:
        return len(self.coordinator.open)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        c = self.coordinator
        return {
            "paketdienste": True,
            "mail": bool(c.config_entry.data.get("mail")),
            "mail_error": c.mail_error,
            "mail_checked": c.mail_checked,
            "handover": c.options[OPT_HANDOVER],
            "parcels": c.shown,
        }


class CountSensor(PaketEntity, SensorEntity):
    """Anzahl der Pakete, auf die eine Bedingung zutrifft."""

    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(self, coordinator, key, match) -> None:
        super().__init__(coordinator, key)
        self._match = match

    @property
    def native_unit_of_measurement(self) -> str:
        return _unit(self.hass, "Pakete", "parcels")

    @property
    def native_value(self) -> int:
        return sum(1 for p in self.coordinator.open if self._match(p))


class NextSensor(PaketEntity, SensorEntity):
    """Beginn des nächsten Zeitfensters."""

    _attr_device_class = SensorDeviceClass.TIMESTAMP

    def _next(self) -> dict[str, Any] | None:
        found = [p for p in self.coordinator.open if p["planned_from"]]
        return min(found, key=lambda p: (p["planned_to"], p["planned_from"]), default=None)

    @property
    def native_value(self):
        p = self._next()
        return dt_util.parse_datetime(p["planned_from"]) if p else None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        p = self._next()
        if not p:
            return {}
        return {k: p[k] for k in ("carrier_name", "title", "planned_to", "exact", "stops")}


class StopsSensor(PaketEntity, SensorEntity):
    """Verbleibende Stopps bis zur nächsten Lieferung."""

    @property
    def native_unit_of_measurement(self) -> str:
        return _unit(self.hass, "Stopps", "stops")

    @property
    def native_value(self) -> int | None:
        return min((p["stops"] for p in self.coordinator.open if p["stops"] is not None), default=None)
