# Wetter-Alarm [WIP/Rework]

> [!CAUTION]
> This is still a work in progress. The current version is not stable and may contain bugs.

## Changelog
- [Changelog](CHANGELOG.md)

![Logo][logo]

[![License][license-shield]](LICENSE)
[![hacs][hacsbadge]][hacs]
[![Project Maintenance][maintenance-shield]][user_profile]


**This component will set up the following platforms.**

| Platform | Description                      |
| -------- | -------------------------------- |
| `sensor` | Show Alert/Weather info from Wetter-Alarm API. |
| `weather` | Show weather info from Wetter-Alarm API. |
| `calendar` | Show Alerts from Wetter-Alarm API. |

## Overview

Wetter-Alarm is an app that alerts you of severe weather events in Switzerland.
I made this integration because the OpenWeatherMap API v3 requires a payment method to be added, even though there is a free quota (which is still inconvenient).
That's why I wanted to create an integration for my favorite weather app. 😊
This Integration will poll the [Wetter-Alarm](https://wetteralarm.ch/) API and expose the available Alerts to Home Assistant.

## Features
- Get Alerts from Wetter-Alarm API as Sensors
- Weather Entry & Forecast in Home Assistant
- Weather Sensors
- Configuration via UI
- Reconfigure via UI
- Search for POIs in Configuration Flow
- Multi-Language Support (English, German, French, Italian)

## Planned Features
- Flood Alerts and other Alerts
- Earthquake Alerts (if available in API, currently not available in the API)
- Avalanche Alerts (if available in API, currently not available in the API)
- Livecam Integration
- and more... :)

## Installation

### Automated (suggested):

Just click here: [![Open in HACS.][my-hacs-badge]][open-in-hacs]

### Manual:

1. Using the tool of choice open the directory (folder) for your HA configuration (where you find `configuration.yaml`).
2. If you do not have a `custom_components` directory (folder) there, you need to create it.
3. In the `custom_components` directory (folder) create a new folder called `wetter-alarm`.
4. Download _all_ the files from the `custom_components/wetter-alarm/` directory (folder) in this repository.
5. Place the files you downloaded in the new directory (folder) you created.
6. Restart Home Assistant

## Configuration

No matter which way you installed the Integration, you need to restart Home Assistant before configuring the integration.

Go to the `Settings -> Devices & Services -> Integrations` tab of your Home Assistant instance.
Click `ADD INTEGRATION` and search for "Wetter-Alarm".
The Configuration flow will start when you click install.

## How to find the ID of your location
You can find the ID of your location in the POI-Folder [here](POIs/).
Since Version 0.4.0 you can also search for POIs in the configuration flow.


## Contributions are welcome!
If you want to contribute to this please read the [Contribution guidelines](CONTRIBUTING.md)

## Credits
Based on Fork of [redlukas/wetter-alarm](https://github.com/redlukas/wetter-alarm).
Code template from [@Ludeeus](https://github.com/ludeeus)'s [integration_blueprint][integration_blueprint]

---

[logo]: https://raw.githubusercontent.com/onekintaro/wetter-alarm/main/logo.png

[integration_blueprint]: https://github.com/custom-components/integration_blueprint

[hacs]: https://hacs.xyz
[hacsbadge]: https://img.shields.io/badge/HACS-Default-green.svg

[license-shield]: https://img.shields.io/github/license/onekintaro/wetter-alarm.svg
[maintenance-shield]: https://img.shields.io/badge/maintainer-%40onekintaro-blue.svg

[user_profile]: https://github.com/onekintaro

[open-in-hacs]: https://my.home-assistant.io/redirect/hacs_repository/?owner=onekintaro&repository=wetter-alarm&category=integration
[my-hacs-badge]: https://my.home-assistant.io/badges/hacs_repository.svg


## Developer mode (0.6.0 development build)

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

Real locations can simulate alerts on their separate diagnostic simulation sensor and calendar, without altering their actual weather data. Local mock test hubs feed synthetic data through the normal parser and coordinator, exercising the regular entities as well. An API-error simulation on a mock test hub intentionally makes its coordinator unavailable; clearing the simulation or waiting for expiry restores it on refresh. Weather simulation lasts until cleared or reloaded. The mock data is not a source of real weather information. Flood and forest-fire scenarios are synthetic; dedicated production APIs and entities for these features are not implemented yet.

The optional developer-mode switch is disabled in the entity registry by default; enable it explicitly if you want it on a dashboard. Diagnostics include environment, availability, and last update, not raw response data. Extended request logging uses the integration's DEBUG log level.

### Local verification

Run `python -m unittest discover -s tests -v` with Python and aiohttp installed. These standalone tests do not require Home Assistant. A live installation test is still required, including options dialog rendering, service registration, test-hub lifecycle and recovery from simulated failures.
