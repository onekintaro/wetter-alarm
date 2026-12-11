from datetime import timedelta
import logging

_LOGGER = logging.getLogger(__name__)

# Neue Gruppierung in verschachtelten Klassen
class Options:
    class Base:
        BASE_CONFIG = "base_config"
        class POI:
            NAME = "poi_name"
            NAME_SHORT = "poi_name_short"

        class Update:
            INTERVAL = "update_interval"
            DEFAULT = 30
            MIN = 30
            TYPE = "update_interval_type"
            TYPE_LIST = ["minutes", "hours"]
            FORCE = "force_update"

        class Language:
            LANGUAGE = "poi_language"
            DEFAULT = "de"
            LIST = ["de", "fr", "it", "en"]

        class Options:
            IS_CONFIGURED = "is_configured"
            REMOVE_UNUSED = "remove_unused"

    class Entity:
        ENTITY_CONFIG = "entity_config"
        class Hub:
            NAME = "hub"
            SENSORS = "hub_sensors"
        class Weather:
            NAME = "weather"
            SENSORS = "weather_sensors"
            ENTITY = "weather_entity"

        class Alert:
            NAME = "alerts"
            class Meteo:
                NAME = "meteo_alerts"
                SENSORS = "meteo_alert_sensors"
                CALENDAR = "meteo_alert_calendar"
            class Hail:
                NAME = "hail_alerts"
                SENSORS = "hail_alert_sensors"
            class Flood:
                NAME = "flood_alerts"
                SENSORS = "flood_alert_sensors"
            class Wind:
                NAME = "wind_alerts"
                SENSORS = "wind_alert_sensors"
            class SnowIce:
                NAME = "snow_alerts"
                SENSORS = "snow_alert_sensors"
            class Avalanche:
                NAME = "avalanche_alerts"
                SENSORS = "avalanche_alert_sensors"
            class Earthquake:
                NAME = "earthquake_alerts"
                SENSORS = "earthquake_alert_sensors"
            class ForestFire:
                NAME = "forest_fire_alerts"
                SENSORS = "forest_fire_alert_sensors"
            class Landslide:
                NAME = "landslide_alerts"
                SENSORS = "landslide_alert_sensors"
            class Personal:
                NAME = "personal_alerts"
                SENSORS = "personal_alert_sensors"

        class Camera:
            NAME = "camera"
            SENSORS = "camera_sensors"
            ENTITY = "camera_entitys"
            MAX = "max_cameras"

        class Maps:
            NAME = "maps"
            LIGHTNING = "lightning_map"
            RAIN = "rain_map"
            SNOW = "snow_map"
            TEMPERATURE = "temperature_map"
            WIND = "wind_map"
            WEATHER = "weather_map"
            FORECAST = "weather_forecast_map"
            SATELLITE = "weather_satellite_map"
            RADAR = "weather_radar_map"
            SUNSHINE = "weather_sunshine_map"


class OptionConsts:
    @staticmethod
    def getName(options=None):
        return (
            (options or {}).get(Options.Base.BASE_CONFIG, {}).get(Options.Base.POI.NAME)
            or Options.Base.POI.NAME
        )

    @staticmethod
    def getLang(options=None):
        lang = (options or {}).get(Options.Base.BASE_CONFIG, {}).get(Options.Base.Language.LANGUAGE)
        return lang if lang in Options.Base.Language.LIST else Options.Base.Language.DEFAULT

    @staticmethod
    def getUpdateInterval(options=None):
        base = (options or {}).get(Options.Base.BASE_CONFIG, {})
        unit = base.get(Options.Base.Update.TYPE)
        value = base.get(Options.Base.Update.INTERVAL)
        default = timedelta(minutes=Options.Base.Update.DEFAULT)
        if unit not in Options.Base.Update.TYPE_LIST or not isinstance(value, (int, float)):
            return default
        try:
            interval = timedelta(**{unit: value})
        except (OverflowError, ValueError):
            return default
        if interval < timedelta(minutes=Options.Base.Update.MIN):
            _LOGGER.warning("Update interval is too short; using the default interval")
            return default
        return interval
