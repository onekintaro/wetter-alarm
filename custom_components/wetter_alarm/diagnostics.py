"""Diagnostics without copying location coordinates or warning payloads."""
from .const import DOMAIN, WETTERALARM_COORDINATOR
from .test_hubs import is_test
from .simulation import DEVELOPER_MODE


async def async_get_config_entry_diagnostics(hass, entry):
    runtime = hass.data.get(DOMAIN, {}).get(entry.entry_id, {})
    coordinator = runtime.get(WETTERALARM_COORDINATOR)
    return {
        "test_hub": is_test(entry),
        "developer_mode": bool(entry.options.get(DEVELOPER_MODE)),
        "api_environment": coordinator._client.environment if coordinator else None,
        "available": coordinator.last_update_success if coordinator else False,
        "last_update": (
            coordinator.last_update.isoformat()
            if coordinator and coordinator.last_update
            else None
        ),
    }
