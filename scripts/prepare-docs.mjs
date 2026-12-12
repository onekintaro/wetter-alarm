import { mkdir, readFile, writeFile, copyFile } from 'node:fs/promises'
import { fileURLToPath } from 'node:url'
import { join } from 'node:path'

const root = fileURLToPath(new URL('../', import.meta.url))
const output = join(root, 'docs', 'public', 'poi-data')
const input = process.env.POI_DATA_FILE || join(root, '.data', 'pois.json')
const pois = JSON.parse(await readFile(input, 'utf8'))
if (!Array.isArray(pois) || !pois.length) {
  throw new Error('Invalid or empty POI dataset')
}
const groups = new Map()
const ids = new Set()

for (const poi of pois) {
  if (!Number.isInteger(poi.poiID) || ids.has(poi.poiID)) {
    throw new Error('Invalid or duplicate POI ID: ' + poi.poiID)
  }
  ids.add(poi.poiID)
  const region = poi.canton ?? 'No-Canton'
  if (!/^(?:[A-Z]{1,2}|No-Canton)$/.test(region)) {
    throw new Error('Unexpected POI region: ' + region)
  }

  if (!groups.has(region)) {
    groups.set(region, [])
  }

  const names = {}
  for (const language of ['de', 'en', 'fr', 'it']) {
    names[language] = [
      poi['parent_label_' + language],
      poi['label_' + language],
    ].filter(Boolean).join(', ')
  }

  groups.get(region).push({
    id: poi.poiID,
    kind: poi.kind,
    names,
    lat: poi.lat,
    lon: poi.long,
  })
}

await mkdir(output, { recursive: true })
await copyFile(join(root, 'logo.png'), join(root, 'docs', 'public', 'logo.png'))

const regions = []
for (const [region, entries] of groups) {
  regions.push({ region, count: entries.length })
  await writeFile(join(output, region + '.json'), JSON.stringify(entries))
}

regions.sort((a, b) => a.region.localeCompare(b.region))
await writeFile(join(output, 'index.json'), JSON.stringify(regions))
console.log('Prepared ' + pois.length + ' POIs in ' + groups.size + ' regions.')
