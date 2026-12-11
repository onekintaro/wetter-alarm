"""Native Wetter-Alarm actions. Test data never enters real weather entities."""
import voluptuous as vol
from homeassistant.core import HomeAssistant, ServiceCall, SupportsResponse
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import config_validation as cv

from .const import DOMAIN, WETTERALARM_COORDINATOR
from .simulation import DEVELOPER_MODE, SCENARIOS, SIMULATION
from .test_hubs import (
    API_ENVIRONMENT,
    ENVIRONMENTS,
    WEATHER_CONDITIONS,
    add_test_hub,
    is_test,
    parent_enabled,
    set_developer_mode as update_developer_mode,
)


def register_services(hass: HomeAssistant) -> None:
    def resolve(call, *, loaded=True, test=None):
        entries = [
            e
            for e in hass.config_entries.async_entries(DOMAIN)
            if test is None or is_test(e) == test
        ]
        entry_id = call.data.get("config_entry_id")
        if not entry_id and len(entries) == 1:
            entry_id = entries[0].entry_id
        entry = next((e for e in entries if e.entry_id == entry_id), None)
        if entry is None:
            raise HomeAssistantError("Select a Wetter-Alarm config entry")
        runtime = hass.data.get(DOMAIN, {}).get(entry.entry_id)
        if loaded and not runtime:
            raise HomeAssistantError("Selected entry is not loaded")
        return entry, runtime

    async def admin(call):
        if call.context.user_id:
            user = await hass.auth.async_get_user(call.context.user_id)
            if not user or not user.is_admin:
                raise HomeAssistantError("Administrator required")

    def test_allowed(entry):
        if not parent_enabled(hass, entry):
            raise HomeAssistantError("Enable developer mode on the parent location first")

    async def set_developer_mode(call):
        await admin(call)
        entry, runtime = resolve(call, loaded=False, test=False)
        enabled = call.data["enabled"]
        await update_developer_mode(hass, entry, enabled)

    async def create_hub(call):
        await admin(call)
        entry, _ = resolve(call, test=False)
        try:
            await add_test_hub(hass, entry, call.data.get("name"))
        except ValueError as exc:
            raise HomeAssistantError(str(exc)) from exc

    async def remove_hub(call):
        await admin(call)
        entry, _ = resolve(call, loaded=False, test=True)
        await hass.config_entries.async_remove(entry.entry_id)

    async def set_environment(call):
        await admin(call)
        entry, _ = resolve(call, loaded=False, test=True)
        test_allowed(entry)
        hass.config_entries.async_update_entry(
            entry, options={**entry.options, API_ENVIRONMENT: call.data["environment"]}
        )
        await hass.config_entries.async_reload(entry.entry_id)

    async def simulate_alert(call):
        entry, runtime = resolve(call)
        if is_test(entry):
            test_allowed(entry)
        try:
            runtime[SIMULATION].start(
                call.data["scenario"],
                call.data["priority"],
                call.data["duration_minutes"],
            )
        except ValueError as exc:
            raise HomeAssistantError(str(exc)) from exc

    async def simulate_weather(call):
        entry, runtime = resolve(call, test=True)
        test_allowed(entry)
        coordinator = runtime[WETTERALARM_COORDINATOR]
        if coordinator._client.environment != "mock":
            raise HomeAssistantError("Weather simulation requires local mock mode")
        coordinator.mock_condition = call.data["condition"]
        coordinator.mock_temperature = call.data["temperature"]
        await coordinator.async_refresh()

    async def simulate_error(call):
        entry, runtime = resolve(call, test=True)
        test_allowed(entry)
        coordinator = runtime[WETTERALARM_COORDINATOR]
        if coordinator._client.environment != "mock":
            raise HomeAssistantError("API failure simulation requires local mock mode")
        runtime[SIMULATION].start("api_error", 1, call.data["duration_minutes"])

    async def clear_simulation(call):
        entry, runtime = resolve(call)
        coordinator = runtime[WETTERALARM_COORDINATOR]
        if is_test(entry):
            test_allowed(entry)
            coordinator.mock_condition, coordinator.mock_temperature = "sunny", 20
        runtime[SIMULATION].clear()

    async def refresh(call):
        _, runtime = resolve(call)
        await runtime[WETTERALARM_COORDINATOR].async_refresh()

    async def test_api(call):
        entry, runtime = resolve(call, loaded=False)
        if is_test(entry):
            test_allowed(entry)
        if runtime:
            coordinator = runtime[WETTERALARM_COORDINATOR]
            await coordinator.async_refresh()
            return {
                "environment": coordinator._client.environment,
                "test_hub": is_test(entry),
                "success": coordinator.last_update_success,
            }
        from .client import WetterAlarmApiClient, CannotConnect
        from homeassistant.helpers.aiohttp_client import async_get_clientsession
        client = WetterAlarmApiClient(entry, async_get_clientsession(hass))
        if client.environment == "mock":
            return {
                "environment": "mock",
                "test_hub": True,
                "success": False,
                "reason": "entry_not_loaded",
            }
        try:
            await client.async_fetch()
        except CannotConnect:
            return {"environment": client.environment, "test_hub": is_test(entry), "success": False}
        return {"environment": client.environment, "test_hub": is_test(entry), "success": True}

    target = {vol.Optional("config_entry_id"): cv.string}
    duration = vol.All(vol.Coerce(int), vol.Range(min=1, max=120))

    def register(name, handler, extra=None, response=False):
        hass.services.async_register(
            DOMAIN,
            name,
            handler,
            schema=vol.Schema({**target, **(extra or {})}),
            **({"supports_response": SupportsResponse.ONLY} if response else {}),
        )

    register("set_developer_mode", set_developer_mode, {vol.Required("enabled"): cv.boolean})
    register("add_test_hub", create_hub, {vol.Optional("name"): cv.string})
    register("remove_test_hub", remove_hub)
    register(
        "set_api_environment",
        set_environment,
        {vol.Required("environment"): vol.In(ENVIRONMENTS)},
    )
    register(
        "simulate_alert",
        simulate_alert,
        {
            vol.Required("scenario"): vol.In(SCENARIOS),
            vol.Optional("priority", default=2): vol.All(
                vol.Coerce(int), vol.Range(min=1, max=3)
            ),
            vol.Optional("duration_minutes", default=15): duration,
        },
    )
    register(
        "simulate_weather",
        simulate_weather,
        {
            vol.Required("condition"): vol.In(WEATHER_CONDITIONS),
            vol.Optional("temperature", default=20): vol.All(
                vol.Coerce(float), vol.Range(min=-80, max=60)
            ),
        },
    )
    register(
        "simulate_api_error",
        simulate_error,
        {vol.Optional("duration_minutes", default=15): duration},
    )
    register("clear_simulation", clear_simulation)
    register("refresh", refresh)
    register("test_api", test_api, response=True)
