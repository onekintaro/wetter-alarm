---
outline: false
---

# Find your location

::: warning Experimental live search
The new control is a development preview. Direct POI ID and coordinate requests succeeded in API tests on 12 December 2026. Name and postal-code search returned HTTP 401. Browser CORS support is not established. No credentials are shipped with this site.
:::

Look up a location directly with Wetter-Alarm. Enter a name or postal code, a known POI ID, or coordinates. Requests are sent only when you submit the form. Copy the resulting POI ID to Home Assistant. Postal codes are displayed when supplied by the API.

<script setup>
import LivePoiDirectory from './components/LivePoiDirectory.vue'
</script>

<ClientOnly>
  <LivePoiDirectory />
</ClientOnly>

The previous static directory is disabled, not deleted. For stable 0.5.7 and published Beta 1, the [original canton lists](https://github.com/onekintaro/wetter-alarm/tree/main/POIs/by-canton) remain available. The [2024 data snapshot](https://github.com/onekintaro/wetter-alarm/tree/data) is retained.
