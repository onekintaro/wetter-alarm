"""Support for Wetter-Alarm weather service."""

import logging
from homeassistant.components.calendar import CalendarEntity, CalendarEvent
from homeassistant.const import STATE_OFF, STATE_ON
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.typing import ConfigType
from homeassistant.util import slugify
import homeassistant.util.dt as dt_util

from .const import (
    DOMAIN,
    WETTERALARM_COORDINATOR
)

from .helpers.const.devices import DeviceConst
from .simulation import SIMULATION

_LOGGER = logging.getLogger(__name__)

async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigType, async_add_entities
) -> None:
    """Add a calendar entity from a config_entry."""
    hass_data = hass.data[DOMAIN][entry.entry_id]
    coordinator = hass_data[WETTERALARM_COORDINATOR]
    if coordinator.data["devices"][DeviceConst.METEO_ALERT]["entries"].get("calendar"):
        async_add_entities([WetterAlarmCalendar(coordinator)])
    if hass_data[SIMULATION].enabled:
        async_add_entities(
            [WetterAlarmSimulationCalendar(coordinator, hass_data[SIMULATION])]
        )


class WetterAlarmCalendar(CalendarEntity):
    """Implementation of Wetter-Alarm alert calendar."""

    def __init__(self, coordinator):
        """Initialize the platform with a data instance and site."""
        self._coordinator = coordinator
        self._attr_name = f"{coordinator._name} Alert Calendar"
        self._attr_unique_id = (
            f"{coordinator._poi_id}_calendar"
            if coordinator.is_test
            else slugify(self._attr_name)
        )
        self._events = []
        self._attr_state = STATE_OFF
        #_LOGGER.debug(f"Setting up Calendar with id {self._attr_unique_id}")
        super().__init__()

    @property
    def name(self):
        """Return the name of the entity."""
        return self._attr_name

    @property
    def unique_id(self):
        """Return the unique id of the entity."""
        return self._attr_unique_id

    @property
    def device_info(self) -> DeviceInfo:
        """Return the device info."""
        return self._coordinator.get_device_info(DeviceConst.METEO_ALERT)

    @property
    def event(self):
        """Return the active or next event."""
        now = dt_util.now()
        return next((event for event in self._events if event.end > now), None)

    @property
    def available(self):
        return self._coordinator.last_update_success

    _attr_should_poll = False

    @property
    def state(self):
        """Return the state of the calendar."""
        now = dt_util.now()
        for event in self._events:
            if event.start <= now < event.end:
                return STATE_ON
        return STATE_OFF

    @property
    def extra_state_attributes(self):
        """Return the state attributes."""
        return {
            "events": [event.as_dict() for event in self._events]
        }

    async def async_added_to_hass(self) -> None:
        """Connect to dispatcher listening for entity data notifications."""
        await super().async_added_to_hass()
        self.async_on_remove(
            self._coordinator.async_add_listener(self._handle_coordinator_update)
        )
        self._handle_coordinator_update()

    @callback
    def _handle_coordinator_update(self) -> None:
        """Handle updated data from the coordinator."""
        #_LOGGER.debug(f"Coordinator data: {self._coordinator.data}")

        events = []
        meteo_alerts = self._coordinator.data['meteo_alerts']
        # Without active alerts the client returns a placeholder entry for the sensors.
        alert_list = meteo_alerts.get("alert_list", []) if meteo_alerts.get("has_alerts") else []
        for alarm in alert_list:
            if isinstance(alarm, dict):
                #_LOGGER.debug(f"Processing alarm: {alarm}")
                start_date = (
                    dt_util.parse_datetime(alarm.get("valid_from"))
                    if isinstance(alarm.get("valid_from"), str)
                    else None
                )
                end_date = (
                    dt_util.parse_datetime(alarm.get("valid_to"))
                    if isinstance(alarm.get("valid_to"), str)
                    else None
                )
                if (
                    start_date
                    and end_date
                    and start_date.tzinfo
                    and end_date.tzinfo
                    and start_date < end_date
                ):
                    event = CalendarEvent(
                        summary=alarm.get("title") or "No Title",
                        start=start_date,
                        end=end_date,
                        description=alarm.get("info") or "",
                        location=alarm.get("region") or ""
                    )
                    events.append(event)
                else:
                    _LOGGER.error(f"Invalid start or end date for alarm: {alarm}")
            else:
                _LOGGER.error(f"Unexpected alarm format: {alarm}")

        self._events = sorted(events, key=lambda event: event.start)
        #_LOGGER.debug(f"Updated events: {self._events}")
        self.async_write_ha_state()

    async def async_get_events(self, hass, start_date, end_date):
        """Get all events in a specific time frame."""
        return [
            event for event in self._events
            if event.start < end_date and event.end > start_date
        ]


class WetterAlarmSimulationCalendar(CalendarEntity):
    """Test calendar, completely separate from the production calendar."""
    _attr_should_poll = False
    _attr_has_entity_name = True
    _attr_translation_key = "simulation"

    def __init__(self, coordinator, simulation):
        self._simulation = simulation
        self._attr_unique_id = f"{coordinator._poi_id}_developer_simulation_calendar"
        self._attr_device_info = coordinator.get_hub_device_info()

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        self.async_on_remove(self._simulation.listen(self.async_write_ha_state))

    @property
    def available(self):
        return self._simulation.enabled

    @property
    def event(self):
        alert = self._simulation.alert
        if alert is None or not alert.has_alert:
            return None
        return CalendarEvent(
            summary=f"[TEST] {alert.scenario}",
            start=alert.start,
            end=alert.end,
            description=f"SIMULATED ONLY – priority {alert.priority}",
        )

    async def async_get_events(self, hass, start_date, end_date):
        event = self.event
        return [event] if event and event.start < end_date and event.end > start_date else []
