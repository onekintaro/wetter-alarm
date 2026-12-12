# Wetter-Alarm for Home Assistant

![Wetter-Alarm integration logo](logo.png)

[![Release](https://img.shields.io/github/v/release/onekintaro/wetter-alarm)](https://github.com/onekintaro/wetter-alarm/releases)
[![HACS](https://img.shields.io/badge/HACS-Default-green.svg)](https://hacs.xyz/)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

Swiss weather forecasts and severe weather alerts in Home Assistant.

This community-maintained custom integration brings Wetter-Alarm data into your dashboards, sensors, calendars and automations. It is independent of the official Wetter-Alarm app and is not an official integration of its provider.

## Getting started

[![Open in HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=onekintaro&repository=wetter-alarm&category=integration)

1. Download Wetter-Alarm in HACS.
2. Restart Home Assistant.
3. Add the integration and select your location.

The current regular release, 0.5.7, requires Home Assistant 2026.8.0 or newer.

## Features

- Current weather and hourly/daily forecasts
- Weather and severe-weather alert sensors
- Calendar events for alerts
- Multiple locations, selected by name or POI ID
- German, English, French and Italian integration translations

The integration is a work in progress. Keep the official warning channels enabled for safety-critical alerts.

## Documentation

The GitHub Pages documentation is being prepared at [onekintaro.github.io/wetter-alarm](https://onekintaro.github.io/wetter-alarm/). Until deployment, use the Markdown guides below.

| Guide | Description |
| --- | --- |
| [Installation](docs/installation.md) | HACS, manual setup and updates |
| [Configuration](docs/configuration.md) | Select a location and configure entities |
| [POI directory](POIs/README.md) | Find location IDs by canton |
| [Entities and alerts](docs/entities.md) | Weather, sensors and calendars |
| [Automation examples](docs/automations.md) | Using alert entities safely |
| [Troubleshooting](docs/troubleshooting.md) | Common setup and update issues |
| [Development](docs/development.md) | Developer mode, test hubs and local development |
| [Changelog](CHANGELOG.md) | Release history |

## Official Wetter-Alarm service

- [Official Wetter-Alarm website](https://wetteralarm.ch/)
- [Android app on Google Play](https://play.google.com/store/apps/details?id=com.yc.weatheralarm)
- [iOS app on the App Store](https://apps.apple.com/ch/app/wetter-alarm-schweiz-meteo/id427969508)

## Contributing and credits

- [@redlukas](https://github.com/redlukas) – original integration and foundation of this fork.
- [@onekintaro](https://github.com/onekintaro) – project maintenance and development.
- [@chriszuercher](https://github.com/chriszuercher) – Home Assistant 2026.11 compatibility and calendar fixes in [PR #2](https://github.com/onekintaro/wetter-alarm/pull/2).
- [@Lutehi-Gregor](https://github.com/Lutehi-Gregor) – earlier weather update issue report and feedback.
- [@Ludeeus](https://github.com/Ludeeus) – [integration blueprint](https://github.com/custom-components/integration_blueprint).

Thanks to everyone who reports issues, tests releases or contributes improvements.

[Contribution guidelines](CONTRIBUTING.md) · [Report an issue](https://github.com/onekintaro/wetter-alarm/issues) · [Releases](https://github.com/onekintaro/wetter-alarm/releases) · [MIT license](LICENSE)
