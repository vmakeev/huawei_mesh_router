"""Huawei router firmware update."""

import logging
from typing import Any, Final

from homeassistant.components.update import (
    UpdateDeviceClass,
    UpdateEntity,
    UpdateEntityFeature,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .client.classes import Feature
from .client.huaweiapi import InvalidActionError
from .helpers import (
    generate_entity_id,
    generate_entity_name,
    generate_entity_unique_id,
    get_coordinator,
)
from .update_coordinator import HuaweiDataUpdateCoordinator

_LOGGER = logging.getLogger(__name__)

_FUNCTION_DISPLAYED_NAME_FIRMWARE: Final = "firmware"
_FUNCTION_UID_FIRMWARE: Final = "update_firmware"

ENTITY_DOMAIN: Final = "update"


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the firmware update entity for Huawei Router component."""
    coordinator = get_coordinator(hass, config_entry)

    if await coordinator.is_feature_available(Feature.FIRMWARE_UPDATE):
        async_add_entities([HuaweiFirmwareUpdate(coordinator)])
    else:
        _LOGGER.debug("Feature '%s' is not supported", Feature.FIRMWARE_UPDATE)


# ---------------------------
#   HuaweiFirmwareUpdate
# ---------------------------
class HuaweiFirmwareUpdate(
    CoordinatorEntity[HuaweiDataUpdateCoordinator], UpdateEntity
):
    _attr_device_class = UpdateDeviceClass.FIRMWARE
    _attr_supported_features = (
        UpdateEntityFeature.INSTALL
        | UpdateEntityFeature.PROGRESS
        | UpdateEntityFeature.RELEASE_NOTES
    )

    def __init__(self, coordinator: HuaweiDataUpdateCoordinator) -> None:
        """Initialize."""
        super().__init__(coordinator)
        self._attr_device_info = coordinator.get_device_info()
        self._attr_name = generate_entity_name(
            _FUNCTION_DISPLAYED_NAME_FIRMWARE, coordinator.primary_router_name
        )
        self._attr_unique_id = generate_entity_unique_id(
            coordinator, _FUNCTION_UID_FIRMWARE
        )
        self.entity_id = generate_entity_id(
            coordinator, ENTITY_DOMAIN, _FUNCTION_DISPLAYED_NAME_FIRMWARE
        )

    @property
    def available(self) -> bool:
        """Return if entity is available."""
        return (
            self.coordinator.is_router_online()
            and self.coordinator.get_firmware_info() is not None
        )

    async def async_added_to_hass(self) -> None:
        """Run when entity about to be added to hass."""
        await super().async_added_to_hass()
        self._handle_coordinator_update()

    @callback
    def _handle_coordinator_update(self) -> None:
        """Handle updated data from the coordinator."""
        info = self.coordinator.get_firmware_info()
        if info:
            self._attr_installed_version = info.installed_version
            self._attr_latest_version = info.latest_version
            self._attr_in_progress = info.in_progress
            self._attr_update_percentage = info.progress
        super()._handle_coordinator_update()

    async def async_release_notes(self) -> str | None:
        """Return the release notes of the new version."""
        info = self.coordinator.get_firmware_info()
        return info.release_notes if info else None

    async def async_install(
        self, version: str | None, backup: bool, **kwargs: Any
    ) -> None:
        """Install the new firmware; the router reboots when it is done."""
        try:
            await self.coordinator.install_firmware_update()
        except InvalidActionError as ex:
            raise HomeAssistantError(str(ex)) from ex
        await self.coordinator.async_request_refresh()
