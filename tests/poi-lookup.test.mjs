import test from 'node:test'
import assert from 'node:assert/strict'
import { lookupUrl, normalizeResults } from '../docs/components/poi-lookup.mjs'

const poi = { id: 145053, kind: 'town_section', zip_value: 8051, canton: 'ZH',
  country_code: 'CH', de: { label: 'Stadtkreis 12', parent_label: 'Zürich' },
  hour_forecasts: [{ temperature: 2 }] }

test('lookup URLs', () => {
  assert.equal(lookupUrl('id', '145053'), 'https://my.wetteralarm.ch/v9/pois/145053.json')
  assert.equal(new URL(lookupUrl('search', 'Zürich')).searchParams.get('query'), 'Zürich')
  assert.equal(new URL(lookupUrl('coordinates', '', '47.4', '8.57')).searchParams.get('long'), '8.57')
  assert.throws(() => lookupUrl('coordinates', '', '', '8.57'))
  assert.throws(() => lookupUrl('id', 'abc'))
})

test('normalize metadata and deduplicate experimental results', () => {
  const row = normalizeResults(poi, 'id')[0]
  assert.equal(row.zip, 8051)
  assert.equal(row.names.de, 'Zürich, Stadtkreis 12')
  assert.equal(row.hour_forecasts, undefined)
  assert.equal(normalizeResults({ results: [poi, poi] }, 'search').length, 1)
  assert.throws(() => normalizeResults({ unexpected: [] }, 'search'))
})
