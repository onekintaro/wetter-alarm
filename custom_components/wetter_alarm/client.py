"""Asynchronous Wetter-Alarm v8 client and response normalization."""
from __future__ import annotations

from datetime import datetime, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
import asyncio
import logging
import aiohttp
from .helpers.weather.mood import mood_convert
from .helpers.const.config import Config as Cfg
from .helpers.const.options import OptionConsts as Opt, Options
from .helpers.common.recursiveSearch import recursive_search

BASE_URL = "https://my.wetteralarm.ch/v8/"
METEO_ALERT_URL = "alarms/meteo.json"
METEO_HAIL_ALERT_URL = "alarms/meteo-and-hail.json"
FLOOD_ALERT_URL = "alarms/flood.json"


class CannotConnect(Exception):
    """API request or response failed."""


class WetterAlarmApiClient:
    def __init__(self, config_entry, session=None):
        self.poi_id = int(config_entry.data[Cfg.POI.ID])
        # Production entries are never switched to non-production hosts.
        from .test_hubs import API_ENVIRONMENT, DEBUG_LOGGING, ENVIRONMENTS, is_test
        self.environment = (
            config_entry.options.get(API_ENVIRONMENT, "mock")
            if is_test(config_entry)
            else "production"
        )
        host = ENVIRONMENTS.get(self.environment)
        self.base_url = f"{host}/v8/" if host else None
        self.poi_url = f"{self.base_url}pois/{self.poi_id}.json" if self.base_url else None
        self.debug = bool(config_entry.options.get(DEBUG_LOGGING, False))
        self.lang = Opt.getLang(config_entry.options)
        self.options = config_entry.options
        self.session = session

    async def _get_json(self, url):
        if not url:
            raise CannotConnect("No remote API in mock mode")
        try:
            if self.debug:
                logging.getLogger(__name__).debug("GET %s", url)
            async with self.session.get(url, timeout=aiohttp.ClientTimeout(total=20)) as response:
                response.raise_for_status()
                data = await response.json()
            if not isinstance(data, dict):
                raise ValueError("Expected JSON object")
            return data
        except (aiohttp.ClientError, TimeoutError, ValueError) as exc:
            raise CannotConnect(f"{url}: {exc}") from exc

    def _enabled(self, option):
        return bool(recursive_search(self.options.get(Options.Entity.ENTITY_CONFIG, {}), option))

    def alert_endpoint(self):
        alert = Options.Entity.Alert
        if self._enabled(alert.Hail.SENSORS):
            return METEO_HAIL_ALERT_URL
        if self._enabled(alert.Meteo.SENSORS) or self._enabled(alert.Meteo.CALENDAR):
            return METEO_ALERT_URL
        return None

    async def async_fetch(self):
        endpoint = self.alert_endpoint()
        if endpoint:
            poi, alerts = await asyncio.gather(
                self._get_json(self.poi_url), self._get_json(self.base_url + endpoint)
            )
        else:
            poi, alerts = await self._get_json(self.poi_url), {"meteo_alarms": []}
        try:
            if int(poi["id"]) != self.poi_id:
                raise ValueError("Unexpected POI ID")
            info = self.parse_poi(poi)
            return self.parse_weather(poi, info), info, self.parse_alerts(alerts)
        except (KeyError, TypeError, ValueError, AttributeError) as exc:
            raise CannotConnect(f"Invalid API response: {exc}") from exc

    def _localized(self, data):
        return data.get(self.lang) or data.get("de") or data.get("en") or {}

    def parse_alerts(self, data):
        alarms = data["meteo_alarms"]
        if not isinstance(alarms, list):
            raise ValueError("Invalid meteo_alarms list")
        result = []
        for alarm in alarms:
            if not isinstance(alarm, dict) or not isinstance(alarm.get("poi_ids"), list):
                raise ValueError("Invalid alarm or POI list")
            if self.poi_id not in alarm["poi_ids"]:
                continue
            text = self._localized(alarm)
            hints = text.get("hints")
            info = (
                "; ".join(str(hint) for hint in hints if hint)
                if isinstance(hints, list)
                else text.get("hint", hints)
            )
            result.append(
                {
                    **{
                        key: alarm.get(key)
                        for key in (
                            "id",
                            "valid_from",
                            "valid_to",
                            "priority",
                            "cantons",
                            "code",
                            "warn_code",
                        )
                    },
                    "region": self._localized(alarm.get("region") or {}).get("name"),
                    "title": text.get("title"),
                    "info": info,
                    "signature": text.get("signature"),
                    "paragraph": text.get("paragraph"),
                }
            )
        placeholder = dict.fromkeys(
            (
                "valid_from",
                "valid_to",
                "priority",
                "region",
                "title",
                "info",
                "signature",
                "paragraph",
                "cantons",
                "code",
                "warn_code",
            )
        )
        placeholder["id"] = 0
        return {
            "selected": 0,
            "has_alerts": bool(result),
            "alert_count": len(result),
            "alert_list": result or [placeholder],
        }

    def parse_poi(self, data):
        text = self._localized(data)
        name = text.get("label")
        parent = text.get("parent_label")
        return {
            "id": data["id"],
            "kind": data.get("kind"),
            "latitude": data.get("lat"),
            "longitude": data.get("long"),
            "timezone": data.get("time_zone"),
            "zip": data.get("zip_value"),
            "canton": data.get("canton"),
            "name": name,
            "parent_name": parent,
            "full_name": f"{parent}, {name}" if parent else name,
            "external_url": text.get("external_url"),
            "geo_subdivision": text.get("geo_subdivision_label"),
            "geo_subdivisions": text.get("geo_subdivisions"),
            "country": text.get("country_label"),
            "is_international": data.get("is_international"),
        }

    def parse_weather(self, data, info=None):
        if info is None:
            info = self.parse_poi(data)
        days, hours = data.get("day_forecasts") or [], data.get("hour_forecasts") or []
        if not isinstance(days, list) or not isinstance(hours, list):
            raise ValueError("Invalid forecast lists")
        days = [
            item
            for item in days
            if isinstance(item, dict) and self._valid_date(item.get("date"))
        ]
        hours = [
            item
            for item in hours
            if isinstance(item, dict) and self._valid_timestamp(item.get("valid_time"))
        ]
        zone = data.get("time_zone") or "UTC"
        try:
            ZoneInfo(zone)
        except ZoneInfoNotFoundError:
            zone = "UTC"
        current = self._combine_forecast_data(days, hours, zone)
        return {
            "poi_name": info["full_name"],
            "poi_geo_subdivision_label": info["geo_subdivision"],
            "current_condition": mood_convert(current.get("mood")),
            "current_temperature": current.get("temperature"),
            "current_wind_speed": current.get("wind_speed_mean"),
            "current_wind_direction": current.get("wind_direction"),
            "day_forecasts": self._format_forecast_daily(days),
            "hour_forecasts": self._format_forecast_hourly(hours),
            "current_ext_data": current,
        }

    @staticmethod
    def _valid_date(value):
        try:
            return isinstance(value, str) and datetime.strptime(value, "%Y-%m-%d") is not None
        except ValueError:
            return False

    @staticmethod
    def _valid_timestamp(value):
        try:
            return isinstance(value, str) and datetime.fromisoformat(value).tzinfo is not None
        except ValueError:
            return False

    def _combine_forecast_data(self, day_forecasts, hour_forecasts, zone="UTC"):
        """Combine daily and hourly forecasts to get current weather data."""
        current_data = {}
        now = datetime.now(timezone.utc)

        # Find the latest day forecast
        latest_day_forecast = None
        for forecast in day_forecasts:
            try:
                forecast_date = datetime.strptime(forecast["date"], "%Y-%m-%d")
            except ValueError:
                continue
            if forecast_date.date() == now.astimezone(ZoneInfo(zone)).date():
                latest_day_forecast = forecast
                break

        # Find the latest hour forecast
        latest_hour_forecast = None
        for forecast in hour_forecasts:
            try:
                forecast_time = datetime.fromisoformat(forecast["valid_time"])
                if forecast_time.tzinfo is None:
                    continue
                forecast_time = forecast_time.astimezone(timezone.utc)
            except ValueError:
                continue
            if forecast_time.date() == now.date() and forecast_time.hour == now.hour:
                latest_hour_forecast = forecast
                break

        # Combine the data
        if latest_day_forecast:
            current_data.update(latest_day_forecast)
        if latest_hour_forecast:
            current_data.update(latest_hour_forecast)

        return current_data

    def _format_forecast_daily(self, forecast_data):
        data = []
        for forecast in forecast_data or []:
            data.append(
                {
                    "datetime": f"{forecast['date']}T12:00:00.000Z",
                    "condition": mood_convert(forecast.get("mood")),
                    "native_temperature": forecast.get("temperature_max"),
                    "native_templow": forecast.get("temperature_min"),
                    "native_wind_speed": forecast.get("wind_speed_max"),
                    "wind_bearing": forecast.get("wind_direction"),
                    "native_precipitation": forecast.get("precipitation_amount"),
                    "precipitation_probability": forecast.get("precipitation_probability"),
                }
            )
        return data

    def _format_forecast_hourly(self, forecast_data):
        data = []
        for forecast in forecast_data or []:
            data.append(
                {
                    "datetime": forecast["valid_time"],
                    "condition": mood_convert(forecast.get("mood")),
                    "native_temperature": forecast.get("temperature"),
                    "native_wind_speed": forecast.get("wind_speed_mean"),
                    "wind_bearing": forecast.get("wind_direction"),
                    "native_precipitation": forecast.get("precipitation_amount"),
                    "precipitation_probability": forecast.get("precipitation_probability"),
                }
            )
        return data

