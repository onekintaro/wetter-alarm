<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { withBase } from 'vitepress'

const region = ref('ZH')
const regions = ref([])
const rows = ref([])
const query = ref('')
const kind = ref('')
const language = ref('de')
const page = ref(1)
const loading = ref(false)
const error = ref('')
const copied = ref('')
const pageSize = 30
let requestId = 0

const names = {
  AG: 'Aargau', AI: 'Appenzell Innerrhoden', AR: 'Appenzell Ausserrhoden',
  BE: 'Bern', BL: 'Basel-Landschaft', BS: 'Basel-Stadt', FR: 'Fribourg',
  GE: 'Genève', GL: 'Glarus', GR: 'Graubünden', JU: 'Jura', LU: 'Luzern',
  NE: 'Neuchâtel', NW: 'Nidwalden', OW: 'Obwalden', SG: 'St. Gallen',
  SH: 'Schaffhausen', SO: 'Solothurn', SZ: 'Schwyz', TG: 'Thurgau',
  TI: 'Ticino', UR: 'Uri', VD: 'Vaud', VS: 'Valais / Wallis',
  ZG: 'Zug', ZH: 'Zürich', FL: 'Liechtenstein', I: 'Italy',
  'No-Canton': 'Other locations',
}

async function getData(name) {
  const response = await fetch(withBase('/poi-data/' + name + '.json'))
  if (!response.ok) {
    throw new Error('Could not load POI data.')
  }
  return response.json()
}

async function loadRegion() {
  const current = ++requestId
  loading.value = true
  error.value = ''
  rows.value = []
  kind.value = ''
  page.value = 1

  try {
    const data = await getData(region.value)
    if (current === requestId) {
      rows.value = data
    }
  } catch (err) {
    if (current === requestId) {
      error.value = err.message
    }
  } finally {
    if (current === requestId) {
      loading.value = false
    }
  }
}

onMounted(async () => {
  try {
    regions.value = await getData('index')
    await loadRegion()
  } catch (err) {
    error.value = err.message
  }
})

watch(region, loadRegion)
watch([query, kind, language], () => { page.value = 1 })

const types = computed(() => [...new Set(rows.value.map(row => row.kind))].sort())
const nameOf = row => row.names[language.value] || row.names.de || row.names.en || ''
const normalize = value => String(value).normalize('NFD').replace(/\p{Diacritic}/gu, '').toLowerCase()

const filtered = computed(() => {
  const term = normalize(query.value.trim())
  return rows.value.filter(row => {
    const matchesType = !kind.value || row.kind === kind.value
    const matchesSearch = !term || String(row.id).includes(term) ||
      Object.values(row.names).some(name => normalize(name).includes(term))
    return matchesType && matchesSearch
  }).sort((a, b) => nameOf(a).localeCompare(nameOf(b), language.value))
})

const pages = computed(() => Math.max(1, Math.ceil(filtered.value.length / pageSize)))
const visible = computed(() => filtered.value.slice(
  (page.value - 1) * pageSize,
  page.value * pageSize,
))

async function copyId(id) {
  try {
    await navigator.clipboard.writeText(String(id))
    copied.value = 'Copied POI ' + id
  } catch {
    copied.value = 'Copy unavailable. Select the ID manually.'
  }
}

function mapLink(row) {
  const params = new URLSearchParams({
    mlat: String(row.lat),
    mlon: String(row.lon),
    zoom: '13',
  })
  return 'https://www.openstreetmap.org/?' + params.toString()
}
</script>

<template>
  <section class="poi-directory" aria-label="POI search">
    <div class="filters">
      <label>
        Canton / region
        <select v-model="region">
          <option v-for="item in regions" :key="item.region" :value="item.region">
            {{ names[item.region] || item.region }} ({{ item.count }})
          </option>
        </select>
      </label>
      <label>
        Name or POI ID
        <input v-model="query" type="search" placeholder="e.g. Zürich or 145053">
      </label>
      <label>
        Location type
        <select v-model="kind">
          <option value="">All types</option>
          <option v-for="type in types" :key="type" :value="type">
            {{ type.replaceAll('_', ' ') }}
          </option>
        </select>
      </label>
      <label>
        Location names
        <select v-model="language">
          <option value="de">Deutsch</option>
          <option value="en">English</option>
          <option value="fr">Français</option>
          <option value="it">Italiano</option>
        </select>
      </label>
    </div>

    <p v-if="loading" role="status">Loading locations…</p>
    <p v-else-if="error" role="alert">{{ error }} <button @click="loadRegion">Retry</button></p>
    <template v-else>
      <p role="status">{{ filtered.length }} locations found</p>
      <div class="table-wrap">
        <table>
          <thead>
            <tr><th>Location</th><th>Type</th><th>POI ID</th><th>Map</th></tr>
          </thead>
          <tbody>
            <tr v-for="row in visible" :key="row.id">
              <td>{{ nameOf(row) }}</td>
              <td>{{ row.kind.replaceAll('_', ' ') }}</td>
              <td>
                <code>{{ row.id }}</code>
                <button class="copy" @click="copyId(row.id)" :aria-label="'Copy POI ' + row.id">
                  Copy
                </button>
              </td>
              <td><a :href="mapLink(row)" target="_blank" rel="noopener noreferrer">OSM</a></td>
            </tr>
          </tbody>
        </table>
      </div>
      <p v-if="!filtered.length">No matching locations in this region.</p>
      <div class="pagination">
        <button :disabled="page <= 1" @click="page--">Previous</button>
        <span>Page {{ page }} of {{ pages }}</span>
        <button :disabled="page >= pages" @click="page++">Next</button>
      </div>
      <p class="copy-status" aria-live="polite">{{ copied }}</p>
    </template>
  </section>
</template>

<style scoped>
.poi-directory {
  margin-top: 24px;
}

.filters {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 16px;
  padding: 20px;
  border: 1px solid var(--vp-c-divider);
  border-radius: 12px;
  background: var(--vp-c-bg-soft);
}

label {
  display: flex;
  flex-direction: column;
  gap: 6px;
  font-weight: 600;
  font-size: 14px;
}

input, select, button {
  border: 1px solid var(--vp-c-divider);
  border-radius: 8px;
  background: var(--vp-c-bg);
  color: var(--vp-c-text-1);
  padding: 8px 12px;
}

button {
  cursor: pointer;
}

button:disabled {
  opacity: 0.45;
  cursor: default;
}

button:not(:disabled):hover {
  border-color: var(--vp-c-brand-1);
}

.table-wrap {
  overflow-x: auto;
}

.copy {
  margin-left: 6px;
  font-size: 12px;
}

.pagination {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.copy-status {
  min-height: 24px;
  font-size: 14px;
  color: var(--vp-c-text-2);
}
</style>
