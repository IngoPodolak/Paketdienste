"""Gemeinsame Basis der Entitäten."""

from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import PaketCoordinator


class PaketEntity(CoordinatorEntity[PaketCoordinator]):
    """Entität am Gerät Paketdienste."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: PaketCoordinator, key: str) -> None:
        super().__init__(coordinator)
        entry = coordinator.config_entry
        self._attr_translation_key = key
        self._attr_unique_id = f"{entry.entry_id}_{key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name="Paketdienste",
            entry_type=DeviceEntryType.SERVICE,
        )
