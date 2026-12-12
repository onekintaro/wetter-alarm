# Entities and alerts

Each configured location provides selected entities through Home Assistant.

| Platform | Purpose |
| --- | --- |
| Sensor | Location information, weather measurements and weather alert information |
| Weather | Current conditions and forecasts |
| Calendar | Weather alert events and their validity periods |

Use the integration's entity settings to select the available groups. Exact entity IDs depend on the location and the existing Home Assistant entity registry.

Weather alerts can overlap in time. A dashboard or automation should not assume that only one alert is active.

The integration depends on the availability and content of the Wetter-Alarm API. Missing data or unavailable entities should be handled in automations. Do not use the integration as your sole source of safety-critical weather warnings.

Dedicated production flood, forest-fire and water measurement integrations are not part of the published 0.5.7 baseline.

[Back to documentation](README.md)
