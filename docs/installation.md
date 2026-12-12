# Installation and updates

## HACS (recommended)

[![Open in HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=onekintaro&repository=wetter-alarm&category=integration)

1. Open Wetter-Alarm in HACS and download the integration.
2. Restart Home Assistant.
3. Open **Settings → Devices & services → Add integration**.
4. Select Wetter-Alarm and follow the [configuration guide](configuration.md).

Version 0.5.7 requires Home Assistant 2026.8.0 or newer.

## Manual installation

Download the desired [GitHub release](https://github.com/onekintaro/wetter-alarm/releases). Copy the contents of `custom_components/wetter_alarm/` into the matching directory in your Home Assistant configuration. Restart Home Assistant.

The folder name uses an underscore.

## Updates and rollback

Back up your Home Assistant configuration before updating. In HACS, download the desired version and restart Home Assistant. Do not delete the existing integration entry just to update the code.

Pre-releases are experimental. Select them deliberately when testing. Reinstall the regular release if necessary; configuration changes introduced by newer versions may require restoring a backup.
