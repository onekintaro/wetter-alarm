# Troubleshooting

## Integration does not load

Check the installed Home Assistant version, restart after installation and inspect Settings → System → Logs for Wetter-Alarm errors.

## Location is not found

Check the canton and location-type filters. Use the [POI directory](pois.md) to find the numeric ID. The database is a bundled snapshot rather than a live location directory.

## Weather data is unavailable

Check the Home Assistant network connection and the integration log. The remote weather service may be temporarily unavailable. Reload the integration if appropriate.

## Reporting an issue

Include the integration version, Home Assistant Core version, reproduction steps and relevant sanitized logs. Do not post authentication tokens or private configuration information.

[Open a GitHub issue](https://github.com/onekintaro/wetter-alarm/issues).
