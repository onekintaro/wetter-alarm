"""Unit tests for live POI metadata and experimental search."""

import sys
import types
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

package = types.ModuleType("wetter_alarm")
package.__path__ = [str(Path(__file__).resolve().parents[1] / "custom_components/wetter_alarm")]
sys.modules.setdefault("wetter_alarm", package)

from wetter_alarm.poi_lookup import PoiLookup, PoiLookupError, normalize_poi, search_results, geoadmin_results


POI = {"id": 145053, "kind": "town_section", "canton": "ZH", "zip_value": 8051,
       "country_code": "CH", "de": {"label": "Stadtkreis 12", "parent_label": "Zürich"},
       "hour_forecasts": [{"temperature": 2}]}


class TestPoiLookup(unittest.IsolatedAsyncioTestCase):
    def test_metadata_compatibility(self):
        poi = normalize_poi(POI)
        self.assertEqual(poi["poiID"], 145053)
        self.assertEqual(poi["zip_value"], 8051)
        self.assertEqual(poi["label_de"], "Stadtkreis 12")
        self.assertEqual(poi["parent_label_de"], "Zürich")
        self.assertNotIn("hour_forecasts", poi)

    def test_search_deduplicates(self):
        self.assertEqual(len(search_results({"results": [POI, POI]})), 1)

    def test_invalid_response(self):
        with self.assertRaises(PoiLookupError):
            search_results({"unexpected": []})

    async def test_unauthorized(self):
        session = MagicMock()
        response = session.get.return_value.__aenter__.return_value
        response.status = 401
        with self.assertRaisesRegex(PoiLookupError, "poi_auth_required"):
            await PoiLookup(session).search("8051")

    async def test_live_id(self):
        session = MagicMock()
        response = session.get.return_value.__aenter__.return_value
        response.status = 200
        response.json = AsyncMock(return_value=POI)
        self.assertEqual((await PoiLookup(session).by_id(145053))["poiID"], 145053)
        self.assertTrue(session.get.call_args.args[0].endswith("/v9/pois/145053.json"))

    async def test_coordinates(self):
        session = MagicMock()
        response = session.get.return_value.__aenter__.return_value
        response.status = 200
        response.json = AsyncMock(return_value=POI)
        await PoiLookup(session).by_location(47.4, 8.57)
        self.assertEqual(session.get.call_args.kwargs["params"], {"lat": 47.4, "long": 8.57})

    def test_geocoder_uses_coordinates_not_foreign_id(self):
        row = {"id": 123, "attrs": {"label": "<b>8051</b> Zürich &amp; Umgebung",
                                     "lat": 47.403, "lon": 8.574}}
        results = geoadmin_results({"results": [row, row]})
        self.assertEqual(results, [{"label": "8051 Zürich & Umgebung",
                                   "lat": 47.403, "lon": 8.574}])

    def test_geocoder_invalid_and_empty(self):
        self.assertEqual(geoadmin_results({"results": []}), [])
        with self.assertRaises(PoiLookupError):
            geoadmin_results({"results": [{"attrs": {"label": "Invalid", "lat": 999, "lon": 0}}]})

    async def test_geocoder_zip_query(self):
        session = MagicMock()
        response = session.get.return_value.__aenter__.return_value
        response.status = 200
        response.json = AsyncMock(return_value={"results": []})
        await PoiLookup(session).search_locations("8051")
        params = session.get.call_args.kwargs["params"]
        self.assertEqual(params["origins"], "zipcode")
        self.assertEqual(params["searchText"], "8051")
        self.assertEqual(params["limit"], 15)
        self.assertEqual(params["returnGeometry"], "true")
        self.assertEqual(session.get.call_count, 1)

    async def test_geocoder_unavailable(self):
        session = MagicMock()
        session.get.return_value.__aenter__.return_value.status = 429
        with self.assertRaisesRegex(PoiLookupError, "poi_geocoding_unavailable"):
            await PoiLookup(session).search_locations("Zürich")

    def test_geocoder_numeric_strings(self):
        row = {"attrs": {"label": "Zürich", "lat": "47.403", "lon": "8.574"}}
        self.assertEqual(geoadmin_results({"results": [row]}),
                         [{"label": "Zürich", "lat": 47.403, "lon": 8.574}])

    def test_geocoder_missing_coordinates(self):
        with self.assertRaises(PoiLookupError):
            geoadmin_results({"results": [{"attrs": {"label": "Zürich"}}]})
