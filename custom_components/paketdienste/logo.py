"""Logos der Dienste ausliefern.

Im Repo liegen keine Logos. Sie kommen aus der installierten Dienst-Integration
oder werden einmalig geladen und lokal behalten.
"""

from __future__ import annotations

import logging
from pathlib import Path

from aiohttp import ClientError, web
from homeassistant.components.http import HomeAssistantView
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .const import CARRIERS, LOGO_URL

_LOGGER = logging.getLogger(__name__)
_FAMILY = "https://raw.githubusercontent.com/ha-parcel-integrations"
_SHOP = "https://www.google.com/s2/favicons?sz=128&domain="
FOLDERS = {"amazon": "amazon_orders"}
SOURCES = {
    "amazon": f"{_FAMILY}/ha-amazon/main/custom_components/amazon_orders/brand/icon.png",
    **{
        s: f"{_FAMILY}/ha-{s}/main/custom_components/{s}/brand/icon.png"
        for s in ("dhl", "dpd", "gls", "hermes", "ups", "fedex")
    },
    "aliexpress": f"{_SHOP}aliexpress.com",
    "temu": f"{_SHOP}temu.com",
    "banggood": f"{_SHOP}banggood.com",
    "joybuy": f"{_SHOP}joybuy.de",
}
_MAX = 300_000


def _image_type(data: bytes) -> str | None:
    if data.startswith(b"\x89PNG"):
        return "image/png"
    if data.startswith(b"\xff\xd8"):
        return "image/jpeg"
    return None


class LogoView(HomeAssistantView):
    """Logo eines Dienstes."""

    url = LOGO_URL + "/{slug}"
    name = "api:paketdienste:logo"
    # <img> kann keine Anmeldung mitschicken; ausgeliefert werden nur öffentliche Logos.
    requires_auth = False

    def __init__(self, hass: HomeAssistant) -> None:
        self._components = Path(hass.config.path("custom_components"))
        self._cache = Path(hass.config.path(".storage", "paketdienste_logos"))
        self._memory: dict[str, bytes] = {}
        self._failed: set[str] = set()

    def _read(self, slug: str) -> bytes | None:
        for path in (
            self._components / FOLDERS.get(slug, slug) / "brand" / "icon.png",
            self._cache / slug,
        ):
            try:
                data = path.read_bytes()
            except OSError:
                continue
            if len(data) <= _MAX and _image_type(data):
                return data
        return None

    def _write(self, slug: str, data: bytes) -> None:
        try:
            self._cache.mkdir(parents=True, exist_ok=True)
            (self._cache / slug).write_bytes(data)
        except OSError:
            _LOGGER.debug("Logo %s nicht gespeichert", slug)

    async def get(self, request: web.Request, slug: str) -> web.Response:
        """Logo liefern oder 404; die Karte zeigt dann ein Kürzel."""
        if slug not in CARRIERS:
            return web.Response(status=404)
        hass: HomeAssistant = request.app["hass"]
        data = self._memory.get(slug) or await hass.async_add_executor_job(self._read, slug)
        if data is None and slug not in self._failed:
            data = await self._download(hass, slug)
        if data is None:
            return web.Response(status=404)
        self._memory[slug] = data
        return web.Response(
            body=data, content_type=_image_type(data), headers={"Cache-Control": "public, max-age=604800"}
        )

    async def _download(self, hass: HomeAssistant, slug: str) -> bytes | None:
        try:
            async with async_get_clientsession(hass).get(SOURCES[slug], timeout=15) as reply:
                data = await reply.content.read(_MAX + 1) if reply.status == 200 else b""
        except (ClientError, TimeoutError):
            data = b""
        if len(data) > _MAX or not _image_type(data):
            self._failed.add(slug)
            return None
        await hass.async_add_executor_job(self._write, slug, data)
        return data
