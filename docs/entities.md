# Entities and alerts

| Platform | Purpose |
| --- | --- |
| Sensor | Location information, weather measurements and alert details |
| Weather | Current conditions and forecasts |
| Calendar | Weather alert events and validity periods |

Enable the desired entity groups in the integration options. Entity IDs depend on your location and the Home Assistant entity registry.

## Alert information

The alert sensors expose the number of warnings and details of the selected warning, including its identifier, priority, title and validity dates. Multiple alerts may overlap. Do not assume that the selected alert represents all active alerts.

The calendar provides events for warnings with valid start and end dates.

## Forecasts

Use Home Assistant's weather card or the `weather.get_forecasts` action to retrieve forecasts supported by the weather entity.

Missing data and temporary API errors are possible. The integration should not be the only source of safety-critical weather warnings.

Production flood, forest-fire and water measurement entities are not part of the published 0.5.7 release.
