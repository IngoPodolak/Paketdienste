"""Aktionen: Paket eintragen, umbenennen, abhaken, entfernen, neu laden."""

from __future__ import annotations

import voluptuous as vol

from homeassistant.core import HomeAssistant, ServiceCall, callback
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import config_validation as cv
from homeassistant.util import dt as dt_util

from .const import CARRIERS, DOMAIN
from .parsers import normalize


@callback
def async_register_services(hass: HomeAssistant) -> None:
    """Aktionen anmelden."""

    def coordinator():
        entries = hass.config_entries.async_loaded_entries(DOMAIN)
        if not entries:
            raise ServiceValidationError("Paketdienste ist nicht eingerichtet")
        return entries[0].runtime_data

    def find(call: ServiceCall):
        coord = coordinator()
        wanted = call.data["parcel"]
        record = coord.book.records.get(wanted) or coord.book.by_track([wanted])
        if record is None:
            raise ServiceValidationError(f"Kein Paket {wanted}")
        return coord, record

    async def add(call: ServiceCall) -> None:
        coord = coordinator()
        number = normalize(call.data["tracking_number"])
        if not 8 <= len(number) <= 40:
            raise ServiceValidationError("Das sieht nicht wie eine Sendungsnummer aus")
        coord.book.add(number, call.data.get("carrier"), call.data.get("name"), dt_util.now())
        coord.async_push()
        await coord.async_request_refresh()

    async def rename(call: ServiceCall) -> None:
        coord, record = find(call)
        record["name"] = call.data["name"].strip()[:120] or None
        coord.async_push()

    async def done(call: ServiceCall) -> None:
        coord, record = find(call)
        record["done"] = True
        record["delivered_at"] = record["delivered_at"] or dt_util.now().isoformat()
        coord.async_push()

    async def remove(call: ServiceCall) -> None:
        # Nur verstecken: sonst holt die nächste Mail das Paket zurück.
        coord, record = find(call)
        record["hidden"] = True
        coord.async_push()

    async def refresh(call: ServiceCall) -> None:
        await coordinator().async_request_refresh()

    parcel = {vol.Required("parcel"): cv.string}
    hass.services.async_register(
        DOMAIN, "add_parcel", add,
        vol.Schema({
            vol.Required("tracking_number"): cv.string,
            vol.Optional("carrier"): vol.In(list(CARRIERS)),
            vol.Optional("name"): cv.string,
        }),
    )
    hass.services.async_register(DOMAIN, "rename_parcel", rename, vol.Schema({**parcel, vol.Required("name"): cv.string}))
    hass.services.async_register(DOMAIN, "mark_delivered", done, vol.Schema(parcel))
    hass.services.async_register(DOMAIN, "remove_parcel", remove, vol.Schema(parcel))
    hass.services.async_register(DOMAIN, "refresh", refresh, vol.Schema({}))
