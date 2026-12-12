"""Persistent test entries and entirely synthetic local API payloads."""
from datetime import datetime, timedelta, timezone
from uuid import uuid4

from .const import DOMAIN
from .simulation import SIMULATION
from .simulation import DEVELOPER_MODE
from .helpers.const.config import Config as Cfg
from .helpers.const.options import Options as Opt

TEST_PARENT = "test_parent"
API_ENVIRONMENT = "api_environment"
DEBUG_LOGGING = "debug_logging"
ENVIRONMENTS = {
    "production": "https://my.wetteralarm.ch",
    "staging": "https://sta.my.wetteralarm.ch",
    "development": "https://dev.my.wetteralarm.ch",
    "mock": None,
}
WEATHER_CONDITIONS = (
    "sunny",
    "cloudy",
    "partlycloudy",
    "rainy",
    "snowy",
    "foggy",
    "stormy",
    "moony",
)


def is_test(entry):
    return bool(entry.data.get(TEST_PARENT))


def parent_enabled(hass, entry):
    parent = hass.config_entries.async_get_entry(entry.data.get(TEST_PARENT, ""))
    return bool(
        parent
        and parent.domain == DOMAIN
        and not is_test(parent)
        and parent.disabled_by is None
        and parent.options.get(DEVELOPER_MODE)
    )


def children(hass, parent):
    return [
        entry
        for entry in hass.config_entries.async_entries(DOMAIN)
        if entry.data.get(TEST_PARENT) == parent.entry_id
    ]


def remove_simulation_entities(registry, entry):
    """Remove only the two opt-in simulation entities of this real location."""
    if is_test(entry):
        return

    poi_id = entry.data.get(Cfg.POI.ID)
    if poi_id is None:
        return

    unique_ids = {
        "sensor": f"{poi_id}_developer_simulation",
        "calendar": f"{poi_id}_developer_simulation_calendar",
    }
    for platform, unique_id in unique_ids.items():
        entity_id = registry.async_get_entity_id(platform, DOMAIN, unique_id)
        if entity_id is None:
            continue
        registered = registry.async_get(entity_id)
        if registered and registered.config_entry_id == entry.entry_id:
            registry.async_remove(entity_id)


async def set_developer_mode(hass, parent, enabled):
    """Persist one source of truth and reconcile only the owner's test entries."""
    if is_test(parent):
        raise ValueError("Developer mode belongs to a real location")
    if bool(parent.options.get(DEVELOPER_MODE)) == enabled:
        return
    hass.config_entries.async_update_entry(
        parent, options={**parent.options, DEVELOPER_MODE: enabled}
    )
    runtime_parent = hass.data.get(DOMAIN, {}).get(parent.entry_id)
    if runtime_parent:
        runtime_parent[SIMULATION].set_enabled(enabled)
    for child in children(hass, parent):
        if child.disabled_by is None:
            runtime = hass.data.get(DOMAIN, {}).get(child.entry_id)
            if runtime and not enabled:
                runtime[SIMULATION].set_enabled(False)
            await hass.config_entries.async_reload(child.entry_id)

    # Rebuild the parent platforms to add or remove opt-in entities.
    if runtime_parent is not None and parent.disabled_by is None:
        await hass.config_entries.async_reload(parent.entry_id)


async def add_test_hub(hass, parent, name=None):
    if (
        is_test(parent)
        or not parent.options.get(DEVELOPER_MODE)
        or parent.disabled_by is not None
    ):
        raise ValueError("Enable developer mode on a real location first")
    names = {entry.title for entry in hass.config_entries.async_entries(DOMAIN)}
    if not name or not name.strip():
        number = 1
        while f"Test-Hub {number}" in names:
            number += 1
        name = f"Test-Hub {number}"
    else:
        name = name.strip()
        if not name.startswith("[TEST] "):
            name = f"[TEST] {name}"
    if name in names:
        raise ValueError("Test hub name already exists")
    result = await hass.config_entries.flow.async_init(
        DOMAIN,
        context={"source": "import"},
        data={TEST_PARENT: parent.entry_id, "name": name},
    )
    if result.get("type") != "create_entry":
        raise ValueError(f"Could not create test hub: {result.get('reason', 'unknown')}")
    return result


def test_entry_payload(parent, name):
    from .helpers.flow.entityOptions import create_options
    from .helpers.const.devices import DeviceConst

    base = {
        **parent.options.get(Opt.Base.BASE_CONFIG, {}),
        Opt.Base.POI.NAME: name,
        Opt.Base.POI.NAME_SHORT: name,
    }
    options = create_options(
        base,
        {
            DeviceConst.WEATHER: [
                Opt.Entity.Weather.ENTITY,
                Opt.Entity.Weather.SENSORS,
            ],
            DeviceConst.METEO_ALERT: [
                Opt.Entity.Alert.Meteo.SENSORS,
                Opt.Entity.Alert.Meteo.CALENDAR,
                Opt.Entity.Alert.Hail.SENSORS,
            ],
        },
    )
    options.update({DEVELOPER_MODE: True, API_ENVIRONMENT: "mock", DEBUG_LOGGING: False})
    data = {
        TEST_PARENT: parent.entry_id,
        Cfg.POI.ID: parent.data[Cfg.POI.ID],
        "test_id": uuid4().hex,
    }
    return data, options


def mock_payload(poi_id, name, simulation, condition="sunny", temperature=20, now=None):
    now = now or datetime.now(timezone.utc)
    hour = now.replace(minute=0, second=0, microsecond=0)
    wet = condition in ("rainy", "snowy", "stormy")
    symbol = {
        "sunny": 10,
        "cloudy": 18,
        "partlycloudy": 11,
        "rainy": 23,
        "snowy": 24,
        "foggy": 2,
        "stormy": 30,
        "moony": -1,
    }[condition]
    common = {
        "mood": condition,
        "wind_speed_max": 15,
        "wind_direction": 180,
        "wind_direction_name": "S",
        "precipitation_probability": 100 if wet else 0,
        "precipitation_amount": 2 if wet else 0,
        "humidity_relative": 85 if wet else 55,
        "temperature_feels_like": temperature,
        "wind_chill_temperature": temperature,
        "uv_index": 0 if wet or condition == "moony" else 2,
        "symbol": symbol,
        "symbol_v2": symbol,
        "lunar_phase": "waxing",
        "lunar_phase_percentage": 50,
        "insolation": 0 if wet else 4,
        "insolation_max": 8,
    }
    poi = {
        "id": poi_id,
        "kind": "town",
        "time_zone": "UTC",
        "country_code": "CH",
        "lat": 47.0,
        "long": 8.0,
        "is_international": False,
        **{
            lang: {"label": name, "country_label": "TEST"}
            for lang in ("de", "en", "fr", "it")
        },
        "day_forecasts": [
            {
                **common,
                "date": (now + timedelta(days=i)).date().isoformat(),
                "temperature_max": temperature + 2,
                "temperature_min": temperature - 4,
            }
            for i in range(7)
        ],
        "hour_forecasts": [
            {
                **common,
                "valid_time": (hour + timedelta(hours=i)).isoformat(),
                "temperature": temperature,
                "wind_speed_mean": 10,
            }
            for i in range(48)
        ],
    }
    alarm = simulation.alert
    alerts = []
    if alarm and alarm.has_alert:
        code = {
            "wind": 6,
            "snow": 5,
            "rain": 4,
            "thunderstorm": 1,
            "hail": 2,
            "ice": 7,
        }.get(alarm.scenario)
        alerts.append(
            {
                "id": 1,
                "poi_ids": [poi_id],
                "valid_from": alarm.start.isoformat(),
                "valid_to": alarm.end.isoformat(),
                "priority": alarm.priority,
                "code": code,
                "warn_code": alarm.scenario,
                "region": {
                    lang: {"name": name} for lang in ("de", "en", "fr", "it")
                },
                **{
                    lang: {
                        "title": f"[TEST] {alarm.scenario}",
                        "hints": ["Synthetic data only"],
                    }
                    for lang in ("de", "en", "fr", "it")
                },
            }
        )
    return poi, {"meteo_alarms": alerts}
