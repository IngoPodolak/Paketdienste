"""Paketdienste: alle Lieferungen an einem Ort."""

from __future__ import annotations

from pathlib import Path

from homeassistant.components.frontend import add_extra_js_url
from homeassistant.components.http import StaticPathConfig
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.start import async_at_started
from homeassistant.helpers.typing import ConfigType

from .const import CARD_FILE, DOMAIN, STATIC_URL, VERSION
from .coordinator import PaketConfigEntry, PaketCoordinator
from .logo import LogoView
from .services import async_register_services

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)
PLATFORMS = [Platform.CALENDAR, Platform.SENSOR]


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Karte, Logos und Aktionen anmelden."""
    await hass.http.async_register_static_paths(
        [StaticPathConfig(STATIC_URL, str(Path(__file__).parent / "frontend"), cache_headers=True)]
    )
    add_extra_js_url(hass, f"{STATIC_URL}/{CARD_FILE}?v={VERSION}")
    hass.http.register_view(LogoView(hass))
    async_register_services(hass)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: PaketConfigEntry) -> bool:
    """Eintrag starten."""
    coordinator = PaketCoordinator(hass, entry)
    await coordinator.async_load()
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    entry.async_on_unload(coordinator.async_close)
    entry.async_on_unload(entry.add_update_listener(_reload))
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    async def started(_hass: HomeAssistant) -> None:
        # Beim Hochfahren sind die Dienst-Integrationen oft später fertig als wir.
        await coordinator.async_request_refresh()

    if not hass.is_running:
        entry.async_on_unload(async_at_started(hass, started))
    return True


async def _reload(hass: HomeAssistant, entry: PaketConfigEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: PaketConfigEntry) -> bool:
    """Eintrag beenden."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def async_remove_entry(hass: HomeAssistant, entry: PaketConfigEntry) -> None:
    """Gespeicherte Pakete mit entfernen."""
    await PaketCoordinator(hass, entry).async_forget()
