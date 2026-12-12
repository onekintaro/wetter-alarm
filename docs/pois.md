---
outline: false
---

# Find your location

Search the bundled Wetter-Alarm POI directory by name or numeric POI ID. Select a canton or other region first, then narrow the results by location type. Use the copy button to paste an ID into Home Assistant.

The directory uses the shared [POI data branch](https://github.com/onekintaro/wetter-alarm/tree/data). The existing snapshot was committed on 4 July 2024; the upstream data date is unknown. This is not a live search of the official service. Postal-code search is not available.

<script setup>
import PoiDirectory from './components/PoiDirectory.vue'
</script>

<ClientOnly>
  <PoiDirectory />
</ClientOnly>

The [original canton lists](https://github.com/onekintaro/wetter-alarm/tree/main/POIs/by-canton) are also available on GitHub.
