# CHANGELOG
> [!IMPORTANT]
> This is still a work in progress. The current version is not stable and may contain bugs.

## 0.6.0-beta.3 (unreleased)
- Request GeoAdmin geometry explicitly, accept numeric coordinate strings and log sanitized response-schema diagnostics.
- Add an opt-in live POI smoke test and additional parser regression tests.

## 0.6.0-beta.2 (2026-12-12; pre-release)
- Add experimental dynamic Swiss location and postal-code search via GeoAdmin, resolving the chosen coordinates to a Wetter-Alarm POI for explicit confirmation.
- Add live POI ID lookup and nearest-location map selection using the v9 API, while preserving existing config-entry IDs and metadata compatibility.
- Include postal codes, country codes and time zones when provided by the API.
- Retain the legacy bundled POI search and native text-search implementation, disabled by default. Native text search requires a supported authorization method; international text search is not available.
- Add localized setup messages and automated POI lookup tests (10 passing). Full live Home Assistant config-flow validation remains pending.
- Fix: Only register simulation sensor and calendar when developer mode is active.
- Fix: Remove stale simulation registry entries from the real location when developer mode is off.
- Fix: Reload the parent location after changing developer mode.

## 0.6.0-beta.1 (pre-release; runtime validation pending)
- Modernize the API client and config/options flows, isolate device settings per entry, remove redundant POI requests, add HTTP timeouts and response validation.
- Support both legacy `hint` and newer `hints` alert fields; guard missing forecast and sensor fields; fix forecast updates and calendar event validation.
- Add native options menus, an optional developer-mode switch, API diagnostics and ten service actions.
- Add opt-in, persistent test hubs with independent mock weather, alerts, calendars and simulated connection failures. No test hubs are created by default.
- Keep real entries on the verified production v8 API. Remote test hosts are selectable on test hubs only; availability and authorization have not been verified.
- Local syntax, parser and simulation tests passed. Full Home Assistant runtime validation pending.

## 0.5.7 (2026-11-05)
- Fix: Update calendar state handling for Home Assistant 2026.11.
- Fix: Handle missing alert dates without failing calendar updates.
- Fix: Stop logging an error in the calendar when no alerts are active.
- Fix: Use the current Home Assistant device registry and calendar callback APIs.
- Fix: Remove deprecated config flow and entity setup arguments.
- Compatibility: Require Home Assistant 2026.8.0 or newer.

## WIP-VERSION 0.5.6-BETA (2021-09-30)
- Moved: Translate Helper to helpers folder
- Moved: consts/ to helpers/const/ folder (still need some more rework)
- Moved: condition.py to helpers folder and renamed to mood.py
- Fix: Imports
- Fix: client.py (.utcnow() was deprecated, replaced with .now(timezone.utc))
- Fix Issue: #1 in weather.py (should now Update weather data correctly 🌞)

## WIP-VERSION 0.5.5-BETA (2021-09-26)
> [!CAUTION]
> You need to Delete all Configured Entities and Reconfigure the Integration, if you are Update from a lower Version. This is due to the rework of the Config.

Changes:
- Rework: Configuration Flow
- Add: Options Flow
- Add: Config/Options Flow helpers
- Rework: API-Client (and renamed from wetter_alarm_client.py to client.py)
- Rework: Constants (removed unused constants)
- Add: Constant Helpers
- Rework: Coordinator
- Fix Issue: #1 (Thanks to @Lutehi-Gregor) in Coordinator (should now Update the Data)
- Rework: Sensor
- Rework: Weather
- Fix: Translate Helper (i should move it to helpers folder 😅, will be fixed in next version)
- Feature[WIP] Add: Button entity (still WIP, not Usable)
- Feature[WIP] Add: Calendar entity (WIP, untested)
- Feature[WIP] Add: Remove unused sensors (WIP, Actually Disabled due Rewrite)
- Add: ContextEntry class for common helpers
- Add: recursive_search function (used in device.py)
- Update Language Files (EN, DE, FR, IT) (see Notes)

> [!NOTE]
> Language Files have been updated. But they need some more work. If you want to help, feel free to open a PR.
> - English: is the Language witch is used for Test and Debug the Integration, but my native language is German, so it may contain some errors. 😅
> - German: is my native language, so it should be the most accurate, but my Grammar is not the best 🫠.
> - French: I'm not a French speaker, so i used ChatGPT :robot: to translate the Language Files. If you are a French speaker and you see any errors, feel free to open a PR.
> - Italian: I'm not a Italian speaker, so i used ChatGPT :robot: to translate the Language Files. If you are a Italian speaker and you see any errors, feel free to open a PR.
> [!TIP]
> If you encounter any issues, feel free to open an issue in the repository. 😊


## WIP-VERSION 0.1.0 to 0.5.4 (NO DATE)
> [!IMPORTANT]
> This Versions are not documented. 😅
