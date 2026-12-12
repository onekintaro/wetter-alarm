"""The Wetter-Alarm integration."""
from __future__ import annotations

import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.components import persistent_notification
from homeassistant.helpers import entity_registry as er

from .const import DOMAIN, WETTERALARM_COORDINATOR, WETTERALARM_DATA
from .helpers.const.options import Options as Opt
from .coordinator import WetterAlarmCoordinator
from .simulation import DEVELOPER_MODE, SIMULATION
from .services import register_services
from .test_hubs import children, is_test, parent_enabled, remove_simulation_entities


_LOGGER = logging.getLogger(__name__)

PLATFORMS: list[Platform] = [Platform.SENSOR, Platform.WEATHER, Platform.CALENDAR, Platform.SWITCH]

async def async_setup(hass: HomeAssistant, config: dict) -> bool:
    """Register integration-wide actions."""
    hass.data.setdefault(DOMAIN, {})
    register_services(hass)
    return True


async def async_setup_entry(hass: HomeAssistant, config_entry: ConfigEntry) -> bool:
    """Set up Wetter-Alarm from a config entry."""

    hass.data.setdefault(DOMAIN, {})
    if is_test(config_entry) and not parent_enabled(hass, config_entry):
        return True
    if not is_test(config_entry) and not config_entry.options.get(DEVELOPER_MODE):
        remove_simulation_entities(er.async_get(hass), config_entry)

    is_configured = config_entry.options.get(Opt.Base.BASE_CONFIG, {}).get(
        Opt.Base.Options.IS_CONFIGURED, False
    )

    if not is_configured:
        persistent_notification.async_create(
            hass,
            "Configuration not completed.",
            title="Wetter-Alarm",
            notification_id=f"wetter_alarm_config_{config_entry.entry_id}"
        )
        _LOGGER.error(f"Wetter-Alarm: Configuration for POI {config_entry.title} not completed. Please use Configure button to complete configuration.")
        return True
    # else:
    #     _LOGGER.error(f"Wetter-Alarm: Configuration for POI {config_entry.title} OK.")

    persistent_notification.async_dismiss(hass, f"wetter_alarm_config_{config_entry.entry_id}")

    coordinator = WetterAlarmCoordinator(
        hass=hass, config_entry=config_entry
    )

    await coordinator.async_config_entry_first_refresh()

    coordinator.register_hub_device()

    hass.data[DOMAIN][config_entry.entry_id] = {
        WETTERALARM_COORDINATOR: coordinator,
        WETTERALARM_DATA: coordinator.data,
        SIMULATION: coordinator.simulation,
    }

    if coordinator.is_test and coordinator._client.environment == "mock":
        from homeassistant.core import callback

        @callback
        def simulation_changed():
            hass.async_create_task(coordinator.async_request_refresh())

        config_entry.async_on_unload(coordinator.simulation.listen(simulation_changed))
    await hass.config_entries.async_forward_entry_setups(config_entry, PLATFORMS)

    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    if entry.entry_id not in hass.data.get(DOMAIN, {}):
        return True
    if unload_ok := await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        hass.data[DOMAIN].pop(entry.entry_id)[SIMULATION].close()

    return unload_ok


async def async_remove_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Remove only test entries owned by a deleted real location."""
    if not is_test(entry):
        for child in children(hass, entry):
            await hass.config_entries.async_remove(child.entry_id)
