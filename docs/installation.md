# Installation and updates

## Home Assistant 2026.11 and newer: Marketplace

1. Open **Settings → Marketplace**.
2. Find Wetter-Alarm or add the [repository](https://github.com/onekintaro/wetter-alarm) via the custom repository link if needed.
3. Select Install and follow the [configuration guide](configuration.md).

For a fresh Marketplace installation, Home Assistant normally opens the setup flow immediately, without a restart. If Home Assistant requests a restart, follow that instruction.

## Home Assistant 2026.8–2026.10: HACS

[![Open in HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=onekintaro&repository=wetter-alarm&category=integration)

Download Wetter-Alarm via HACS. Restart if required, then open **Settings → Devices & services → Add integration** and select Wetter-Alarm.

The minimum supported Home Assistant version for 0.5.7 is 2026.8.0.

## Manual installation

Download the desired [release](https://github.com/onekintaro/wetter-alarm/releases). Copy the contents of `custom_components/wetter_alarm/` into the matching directory in the Home Assistant configuration. Restart if the integration is not discovered or Home Assistant requires it.

## Updates and rollback

Back up the Home Assistant configuration, install the desired version and restart Home Assistant to load changed Python modules. Reloading a hub is not a substitute for a code-update restart.

Configuration changes, test hubs and simulations normally do not require a full restart. Pre-releases are experimental; use them deliberately.

See the [Home Assistant 2026.11 release notes](https://www.home-assistant.io/blog/2026/11/04/release-202611/) for the Marketplace transition.
