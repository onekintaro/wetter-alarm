# Installation and updates

## HACS

1. Open HACS in Home Assistant and locate Wetter-Alarm.
2. Download the integration. For normal use, choose the latest regular release.
3. Restart Home Assistant.
4. Open Settings > Devices & services > Add integration and select Wetter-Alarm.

## Manual installation

Copy the contents of `custom_components/wetter_alarm/` from the desired release into the matching directory inside your Home Assistant configuration folder. Restart Home Assistant.

The integration domain and directory name use an underscore, not a hyphen.

## Updates

Use HACS to download the desired version, then restart Home Assistant. Do not remove an existing configuration entry simply to update the integration.

Version 0.5.7 requires Home Assistant 2026.8.0 or newer.

Pre-releases are intended for testing and may contain regressions. Back up your configuration before switching versions.

[Back to documentation](README.md)
