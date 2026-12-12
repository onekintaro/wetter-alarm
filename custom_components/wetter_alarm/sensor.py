from __future__ import annotations

import logging
from datetime import datetime
from typing import Any

from homeassistant.components.sensor import SensorEntity, SensorDeviceClass
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import ATTR_ATTRIBUTION
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.helpers.entity_registry import async_get as async_get_entity_registry

from .const import (
    DOMAIN, WETTERALARM_COORDINATOR
)
from .coordinator import WetterAlarmCoordinator
from .simulation import SIMULATION
from homeassistant.helpers.entity import EntityCategory
from .helpers.sensor.remove import remove_unused_sensors

from .helpers.const.entities import WAEntityDescription

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant, config_entry: ConfigEntry, async_add_entities: AddEntitiesCallback
):
    # _LOGGER.error(f"async_setup_entry called with config_entry {config_entry}")

    hass_data = hass.data[DOMAIN][config_entry.entry_id]
    options = config_entry.options
    # _LOGGER.error(f"WA Options {options}")

    coordinator = hass_data[WETTERALARM_COORDINATOR]

    sensors = []

    for device_name, device_info in coordinator.data['devices'].items():
        if device_info['active']:
            sensors += [
                WetterAlarmSensorEntity(coordinator, device_name, description)
                for description in device_info['entries'].get('sensor', [])
            ]

    # _LOGGER.error(f"async_setup_entry called with sensors {sensors}")

    if hass_data[SIMULATION].enabled:
        sensors.append(
            WetterAlarmSimulationSensor(coordinator, hass_data[SIMULATION])
        )
    async_add_entities(sensors)

    #TODO: Remove unused sensors Repair!
    # if not options.get("alert_sensors"):
    #     await remove_unused_sensors(hass, config_entry, ALERT_SENSORS_LIST)
    # if not options.get("weather_sensors"):
    #     await remove_unused_sensors(hass, config_entry, WEATHER_SENSORS_LIST)

class WetterAlarmSensorEntity(CoordinatorEntity, SensorEntity):
    """Representation of a Wetter-Alarm Sensor."""

    entity_description: WAEntityDescription
    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: WetterAlarmCoordinator,
        device_name: str,
        description: WAEntityDescription,
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator)
        self.entity_description = description
        self._coordinator = coordinator
        self.device_name = device_name
        self._attr_unique_id = f"{coordinator._poi_id}_{description.key}"
        self._attr_translation_key = description.key
        self._attr_translation_placeholders = {"poi_name": coordinator._name}

    @property
    def native_value(self) -> Any:
        """Return the state of the sensor."""
        try:
            value = self.entity_description.value_fn(self._coordinator.data)
        except (KeyError, TypeError, IndexError):
            return None
        if isinstance(value, (list, tuple)):
            return ", ".join(map(str, value))
        if (
            self.entity_description.device_class == SensorDeviceClass.TIMESTAMP
            and isinstance(value, str)
        ):
            try:
                value = datetime.fromisoformat(value.replace("Z", "+00:00"))
                if value.tzinfo is None:
                    return None
            except ValueError as e:
                _LOGGER.error(f"Error parsing datetime for {self.entity_description.key}: {e}")
                return None
        return value

    @property
    def icon(self):
        """Return the icon of the sensor."""
        return self.entity_description.icon

    @property
    def device_info(self) -> DeviceInfo:
        """Return the device info."""
        return self._coordinator.get_device_info(self.device_name)

    @property
    def extra_state_attributes(self):
        """Return the state attributes of the device."""
        return {
            ATTR_ATTRIBUTION: "Data provided by Wetter-Alarm",
        }

    @property
    def available(self):
        """Return if state is available."""
        return super().available and self._coordinator.data is not None




class WetterAlarmSimulationSensor(SensorEntity):
    """Explicitly separate test state, never a production warning sensor."""

    _attr_has_entity_name = True
    _attr_should_poll = False
    _attr_translation_key = "simulation"
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_icon = "mdi:flask-outline"

    def __init__(self, coordinator, simulation):
        self._simulation = simulation
        self._attr_unique_id = f"{coordinator._poi_id}_developer_simulation"
        self._attr_device_info = coordinator.get_hub_device_info()

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        self.async_on_remove(self._simulation.listen(self.async_write_ha_state))

    @property
    def available(self):
        return self._simulation.enabled

    @property
    def native_value(self):
        return self._simulation.alert.scenario if self._simulation.alert else "idle"

    @property
    def extra_state_attributes(self):
        alert = self._simulation.alert
        return {
            "simulated": True,
            "has_alerts": bool(alert and alert.has_alert),
            "priority": alert.priority if alert and alert.has_alert else None,
            "valid_from": alert.start.isoformat() if alert else None,
            "valid_to": alert.end.isoformat() if alert else None,
        }
