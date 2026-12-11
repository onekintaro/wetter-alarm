from datetime import timedelta, datetime, timezone
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers import device_registry as dr
import logging

from .client import WetterAlarmApiClient, CannotConnect
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from .const import DOMAIN
from .helpers.const.config import Config as Cfg
from .helpers.const.options import OptionConsts as Opt, Options
from .helpers.const.devices import Device, DeviceConst
from .test_hubs import is_test, mock_payload, parent_enabled
from .simulation import Simulation, DEVELOPER_MODE

_LOGGER = logging.getLogger(__name__)

class WetterAlarmCoordinator(DataUpdateCoordinator):
    """Custom Wetter-Alarm Coordinator"""

    def __init__(self, hass: HomeAssistant, config_entry) -> None:
        self.is_test = is_test(config_entry)
        self._poi_id = (
            f"test-{config_entry.data['test_id']}"
            if self.is_test
            else config_entry.data[Cfg.POI.ID]
        )
        self.simulation = Simulation(self.is_test or bool(config_entry.options.get(DEVELOPER_MODE)))
        self.mock_condition = "sunny"
        self.mock_temperature = 20
        self._name = Opt.getName(config_entry.options)
        self._logger = _LOGGER
        self.last_update = None
        self._config_entry = config_entry
        self._hub_device_id: str | None = None

        self._devices = Device.getEntries(config_entry.options)
        self._client = WetterAlarmApiClient(config_entry, async_get_clientsession(hass))

        update_interval = Opt.getUpdateInterval(config_entry.options)
        #_LOGGER.error(f"Update interval set to: {update_interval}")

        super().__init__(
            hass=hass,
            logger=_LOGGER,
            name=self._name,
            config_entry=config_entry,
            update_interval=update_interval,
        )

    def get_device_info(self, device_name: str) -> DeviceInfo:
        """Return the device info based on device name."""
        device_info = self._devices.get(device_name, {})
        if device_info and device_name != DeviceConst.HUB:
            return DeviceInfo(
                identifiers={(DOMAIN, f"{self._poi_id}-{device_name}")},
                translation_key=device_name,
                translation_placeholders={"poi_name_short": self._name},
                manufacturer="Wetter-Alarm",
                model="TEST / Simulation" if self.is_test else "API v8",
                entry_type="service",
                via_device_id=self._hub_device_id if device_info['active'] else None,
            )
        return self.get_hub_device_info()

    def register_hub_device(self) -> None:
        """Register the hub device before registering devices connected to it."""
        hub_device = dr.async_get(self.hass).async_get_or_create(
            config_entry_id=self._config_entry.entry_id,
            identifiers={(DOMAIN, f"{self._poi_id}-hub")},
            translation_key=DeviceConst.HUB,
            translation_placeholders={"poi_name_short": self._name},
            manufacturer="Wetter-Alarm",
            model="TEST / Simulation" if self.is_test else "API v8",
            entry_type="service",
        )
        self._hub_device_id = hub_device.id

    def get_hub_device_info(self) -> DeviceInfo:
        """Return the device info for the city."""
        return DeviceInfo(
            identifiers={(DOMAIN, f"{self._poi_id}-hub")},
            translation_key=DeviceConst.HUB,
            translation_placeholders={"poi_name_short": self._name},
            manufacturer="Wetter-Alarm",
            model="TEST / Simulation" if self.is_test else "API v8",
            entry_type="service"
        )

    async def _async_update_data(self) -> dict:
        """Fetch data from API endpoint."""
        try:
            if self.is_test and not parent_enabled(self.hass, self._config_entry):
                raise CannotConnect("Test hub disabled by parent configuration")
            if self.is_test and self._client.environment == "mock":
                if self.simulation.alert and self.simulation.alert.scenario == "api_error":
                    raise CannotConnect("Simulated API failure")
                poi, alerts = mock_payload(
                    self._client.poi_id,
                    self._name,
                    self.simulation,
                    self.mock_condition,
                    self.mock_temperature,
                )
                info_data = self._client.parse_poi(poi)
                weather_data = self._client.parse_weather(poi, info_data)
                alert_data = self._client.parse_alerts(alerts)
            else:
                weather_data, info_data, alert_data = await self._client.async_fetch()
        except CannotConnect as exc:
            raise UpdateFailed(str(exc)) from exc
        self.last_update = datetime.now(timezone.utc)

        api_data = {
            'devices': self._devices,
            'meteo_alerts': alert_data,
            'weather_data': weather_data,
            'info_data': info_data,
            'last_update': self.last_update
        }

        # _LOGGER.error("Device data: %s", self._devices)
        # _LOGGER.error("Alert data: %s", alert_data)
        # _LOGGER.error("Weather data: %s", weather_data)
        # _LOGGER.error("Info data: %s", info_data)
        # _LOGGER.error("Last update: %s", self.last_update)

        # _LOGGER.error("Data: %s", api_data)


        return api_data

    def get_alert_count(self, alert_list) -> int:
        """Return the number of alerts in the list."""
        length = len(alert_list)
        if length == 1 and alert_list[0].get('id') == 0:
            return 0
        return length
