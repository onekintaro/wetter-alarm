# Configure a location

Open **Settings → Devices & services → Add integration → Wetter-Alarm**.

## Select a location

Choose the API language and the location selection method:

- **POI ID:** Enter a numeric location ID from the [POI directory](pois.md).
- **Search:** Select the location types, optionally choose a canton and enter a place name. Without a canton, provide a search term.

The default types are towns and town sections. Change the type filter for mountains, airports or other points of interest. If several locations match, select the desired result.

## Configure the hub

Choose the display name, language, update interval and entity groups offered by the configuration dialog. The hub represents one location and its associated devices.

Add another integration entry to monitor a different location.

## Postal codes and map search

::: tip Development preview
The development branch switches to live POI ID lookup and nearest-location map selection, with experimental text / postal-code search. The public text search endpoint currently returns HTTP 401. The instructions above still apply to stable 0.5.7 and published Beta 1.
:::

The packaged POI database does not contain postal codes. The current configuration search matches names rather than postal codes. Map selection is not available in the published configuration flow.
