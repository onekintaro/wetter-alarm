# Beta 1 developer tools

::: warning Version-specific reference
This page documents the published 0.6.0-beta.1. The next beta will change simulation behavior. Do not assume these instructions apply to future versions.
:::

Open **Settings → Devices & services → Wetter-Alarm → Configure** on a real location.
The options menu contains general settings, entities, API connection information and developer options.
Developer mode is off by default. When enabled, the menu offers **Add test hub** and, if applicable, **Remove test hub**. No test entries are created automatically. Test hubs are separate config entries with a stable random identity and their own devices, weather, alert sensors and calendar. Removing a real location also removes its owned test hubs. Disabling developer mode unloads the test hub platforms but preserves their configuration; re-enabling it reloads them. Active simulations are not persisted.

Each test hub defaults to locally generated, synthetic data (no network requests). Its API settings can select Production, Staging, Development or local mock data. Only use remote test environments if you have permission. They have not yet been verified; switching a real entry to test hosts is deliberately unsupported. The stable v8 endpoint paths remain unchanged pending verification of newer paths.

In **Developer tools → Actions**, select the desired Wetter-Alarm configuration entry. The native configuration-entry picker avoids manually entering an ID. Actions that create or remove hubs or change developer/API settings require administrator access when called by a user.

| Action | Purpose |
| --- | --- |
| `wetter_alarm.set_developer_mode` | Toggle developer mode for a real location |
| `wetter_alarm.add_test_hub` | Create a named or automatically numbered test entry |
| `wetter_alarm.remove_test_hub` | Remove a test entry (never a real entry) |
| `wetter_alarm.set_api_environment` | Change a test entry's API host |
| `wetter_alarm.simulate_alert` | Simulate one alert for 1–120 minutes |
| `wetter_alarm.simulate_weather` | Set mock weather and temperature |
| `wetter_alarm.simulate_api_error` | Make a local mock hub unavailable temporarily |
| `wetter_alarm.clear_simulation` | Clear alerts, reset local weather |
| `wetter_alarm.refresh` | Request an immediate refresh |
| `wetter_alarm.test_api` | Return connection/update success as action response data |

Example (replace `config_entry_id` with the chosen test hub's ID):

```yaml
action: wetter_alarm.simulate_alert
data:
  config_entry_id: YOUR_TEST_ENTRY_ID
  scenario: flood
  priority: 3
  duration_minutes: 30
```

In the published Beta 1, real locations can simulate alerts on their separate diagnostic simulation sensor and calendar, without altering their actual weather data. Local mock test hubs feed synthetic data through the normal parser and coordinator, exercising the regular entities as well. An API-error simulation on a mock test hub intentionally makes its coordinator unavailable; clearing the simulation or waiting for expiry restores it on refresh. Weather simulation lasts until cleared or reloaded. The mock data is not a source of real weather information. Flood and forest-fire scenarios are synthetic; dedicated production APIs and entities for these features are not implemented yet.

The optional developer-mode switch is disabled in the entity registry by default; enable it explicitly if you want it on a dashboard. Diagnostics include environment, availability, and last update, not raw response data. Extended request logging uses the integration's DEBUG log level.

### Local verification

Run `python -m unittest discover -s tests -v` with Python and aiohttp installed. These standalone tests do not require Home Assistant. A live installation test is still required, including options dialog rendering, service registration, test-hub lifecycle and recovery from simulated failures.
