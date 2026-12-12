const base = 'https://my.wetteralarm.ch'

export function lookupUrl(mode, query, lat, lon) {
  const text = String(query).trim()
  if (mode === 'id') {
    if (!/^[1-9][0-9]{0,8}$/.test(text)) throw new Error('Enter a valid numeric POI ID.')
    return base + '/v9/pois/' + text + '.json'
  }
  if (mode === 'coordinates') {
    if (String(lat).trim() === '' || String(lon).trim() === '' ||
        !Number.isFinite(Number(lat)) || !Number.isFinite(Number(lon)) ||
        Math.abs(Number(lat)) > 90 || Math.abs(Number(lon)) > 180) {
      throw new Error('Enter valid latitude and longitude.')
    }
    return base + '/v9/search/current_poi.json?' + new URLSearchParams({ lat, long: lon })
  }
  if (mode !== 'search') throw new Error('Unknown lookup method.')
  if (text.length < 2) throw new Error('Enter at least two characters.')
  return base + '/v8/search.json?' + new URLSearchParams({ query: text })
}

export function normalizeResults(body, mode) {
  const rows = mode === 'search' ? (Array.isArray(body) ? body : body?.results) : [body]
  if (!Array.isArray(rows)) throw new Error('Unexpected API response format.')
  const unique = new Map()
  for (const row of rows) {
    if (!Number.isSafeInteger(row?.id) || row.id <= 0) throw new Error('Unexpected POI ID.')
    const names = {}
    for (const lang of ['de', 'fr', 'it', 'en']) {
      names[lang] = [row[lang]?.parent_label, row[lang]?.label].filter(Boolean).join(', ')
    }
    if (!Object.values(names).some(Boolean)) throw new Error('Unexpected POI name format.')
    unique.set(row.id, {
      id: row.id, names, kind: row.kind || 'unknown', zip: row.zip_value ?? null,
      region: row.canton ?? null, country: row.country_code ?? null,
      lat: row.lat, lon: row.long,
    })
  }
  return [...unique.values()]
}
