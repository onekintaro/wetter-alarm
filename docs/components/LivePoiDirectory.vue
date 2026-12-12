<script setup>
import { ref, onBeforeUnmount, watch } from 'vue'
import { lookupUrl, normalizeResults } from './poi-lookup.mjs'

const mode = ref('search')
const query = ref('')
const lat = ref('')
const lon = ref('')
const language = ref('de')
const rows = ref([])
const loading = ref(false)
const attempted = ref(false)
const error = ref('')
const url = ref('')
const copied = ref('')
let controller
let requestId = 0

function reset() {
  requestId++
  controller?.abort()
  loading.value = false
  attempted.value = false
  rows.value = []
  error.value = ''
  url.value = ''
  copied.value = ''
}
watch(mode, reset)
onBeforeUnmount(reset)

async function search() {
  reset()
  let target
  const method = mode.value
  try {
    target = lookupUrl(method, query.value, lat.value, lon.value)
  } catch (err) {
    error.value = err.message
    return
  }
  url.value = target
  const current = ++requestId
  controller = new AbortController()
  const active = controller
  const timer = setTimeout(() => active.abort(), 20000)
  loading.value = true
  attempted.value = true
  try {
    const response = await fetch(target, {
      signal: active.signal,
      credentials: 'omit',
      headers: { Accept: 'application/json' },
    })
    if (response.status === 401 || response.status === 403) {
      throw new Error('The search service requires authorization. Try POI ID or coordinates.')
    }
    if (!response.ok) throw new Error('API returned HTTP ' + response.status)
    const result = normalizeResults(await response.json(), method)
    if (current === requestId) rows.value = result
  } catch (err) {
    if (current !== requestId) return
    error.value = err.name === 'AbortError' ? 'Request timed out.' :
      err instanceof TypeError ? 'Browser request failed. The API may not permit cross-origin requests (CORS).' :
      err.message
  } finally {
    clearTimeout(timer)
    if (current === requestId) loading.value = false
  }
}

const nameOf = row => row.names[language.value] || row.names.de || Object.values(row.names).find(Boolean)
async function copyId(id) {
  try {
    await navigator.clipboard.writeText(String(id))
    copied.value = 'Copied POI ' + id
  } catch {
    copied.value = 'Copy unavailable. Select the ID manually.'
  }
}
function mapLink(row) {
  return 'https://www.openstreetmap.org/?' + new URLSearchParams({
    mlat: String(row.lat), mlon: String(row.lon), zoom: '13',
  })
}
</script>

<template>
  <section class="live-poi" aria-label="Live POI search">
    <form class="filters" @submit.prevent="search">
      <label>Lookup method
        <select v-model="mode">
          <option value="search">Name / postal code (experimental)</option>
          <option value="id">POI ID</option>
          <option value="coordinates">Nearest location by coordinates</option>
        </select>
      </label>
      <label v-if="mode !== 'coordinates'">
        {{ mode === 'id' ? 'POI ID' : 'Location or postal code' }}
        <input v-model="query" type="text" required :placeholder="mode === 'id' ? '145053' : 'Zürich or 8051'">
      </label>
      <template v-else>
        <label>Latitude <input v-model="lat" type="number" step="any" min="-90" max="90" required placeholder="47.403"></label>
        <label>Longitude <input v-model="lon" type="number" step="any" min="-180" max="180" required placeholder="8.574"></label>
      </template>
      <label>Location names
        <select v-model="language">
          <option value="de">Deutsch</option><option value="en">English</option>
          <option value="fr">Français</option><option value="it">Italiano</option>
        </select>
      </label>
      <button type="submit" :disabled="loading">{{ loading ? 'Searching…' : 'Search live' }}</button>
    </form>
    <p v-if="loading" role="status">Contacting Wetter-Alarm…</p>
    <p v-else-if="error" role="alert">{{ error }}</p>
    <template v-else-if="attempted">
      <p role="status">{{ rows.length }} locations found</p>
      <div v-if="rows.length" class="table-wrap">
        <table>
          <thead><tr><th>Location</th><th>Postal code</th><th>Region / country</th><th>Type</th><th>POI ID</th><th>Map</th></tr></thead>
          <tbody>
            <tr v-for="row in rows" :key="row.id">
              <td>{{ nameOf(row) }}</td><td>{{ row.zip ?? '—' }}</td>
              <td>{{ [row.region, row.country].filter(Boolean).join(' / ') || '—' }}</td>
              <td>{{ row.kind.replaceAll('_', ' ') }}</td>
              <td><code>{{ row.id }}</code> <button type="button" @click="copyId(row.id)">Copy</button></td>
              <td><a v-if="Number.isFinite(row.lat) && Number.isFinite(row.lon)" :href="mapLink(row)" target="_blank" rel="noopener noreferrer">OSM</a></td>
            </tr>
          </tbody>
        </table>
      </div>
      <p aria-live="polite">{{ copied }}</p>
    </template>
    <p v-if="url && !loading">
      <a :href="url" target="_blank" rel="noopener noreferrer">Open the original API response in a new tab</a>.
      This direct link can help diagnose browser restrictions; it does not bypass authorization.
    </p>
  </section>
</template>

<style scoped>
.live-poi { margin-top: 24px; }
.filters { display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr)); gap: 16px; padding: 20px; border: 1px solid var(--vp-c-divider); border-radius: 12px; background: var(--vp-c-bg-soft); align-items: end; }
label { display: flex; flex-direction: column; gap: 6px; font-size: 14px; font-weight: 600; }
input, select, button { min-width: 0; padding: 8px 12px; border: 1px solid var(--vp-c-divider); border-radius: 8px; background: var(--vp-c-bg); color: var(--vp-c-text-1); }
button { cursor: pointer; }
button:disabled { opacity: .5; cursor: default; }
button:not(:disabled):hover { border-color: var(--vp-c-brand-1); }
.table-wrap { overflow-x: auto; }
</style>
