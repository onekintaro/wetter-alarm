"""Experimental live POI lookup, independent of weather polling."""

from __future__ import annotations

import aiohttp

BASE_URL = "https://my.wetteralarm.ch"
LANGUAGES = ("de", "fr", "it", "en")


class PoiLookupError(Exception):
    """A location lookup failed."""

    def __init__(self, reason):
        self.reason = reason
        super().__init__(reason)


def normalize_poi(data):
    """Keep metadata only and preserve the existing config-entry field names."""
    if not isinstance(data, dict):
        raise PoiLookupError("poi_response_invalid")
    poi_id = data.get("id")
    if type(poi_id) is not int or poi_id <= 0:
        raise PoiLookupError("poi_response_invalid")
    labels = {
        lang: data.get(lang) if isinstance(data.get(lang), dict) else {}
        for lang in LANGUAGES
    }
    fallback = next(
        (labels[lang]["label"] for lang in LANGUAGES if labels[lang].get("label")),
        None,
    )
    if not fallback:
        raise PoiLookupError("poi_response_invalid")
    result = {"poiID": poi_id}
    for key in ("kind", "lat", "long", "canton", "zip_value", "country_code",
                "time_zone", "geoname_id", "is_international"):
        result[key] = data.get(key)
    result["kind"] = result["kind"] or "unknown"
    for lang, info in labels.items():
        result[f"label_{lang}"] = info.get("label") or fallback
        result[f"parent_label_{lang}"] = info.get("parent_label")
        result[f"external_url_{lang}"] = info.get("external_url")
    return result


def poi_label(poi, lang):
    name = ", ".join(str(v) for v in (
        poi.get(f"parent_label_{lang}"), poi.get(f"label_{lang}")
    ) if v)
    region = poi.get("canton") or poi.get("country_code")
    suffix = " ".join(str(v) for v in (poi.get("zip_value"), region) if v)
    return f"{name} ({suffix})" if suffix else name


def search_results(data):
    """Experimental adapter: the upstream search response is not yet verified."""
    rows = data.get("results") if isinstance(data, dict) else data
    if not isinstance(rows, list):
        raise PoiLookupError("poi_response_invalid")
    unique = {}
    for row in rows:
        poi = normalize_poi(row)
        unique[poi["poiID"]] = poi
    return list(unique.values())


class PoiLookup:
    def __init__(self, session):
        self.session = session

    async def _request(self, path, params=None):
        try:
            async with self.session.get(
                BASE_URL + path, params=params,
                timeout=aiohttp.ClientTimeout(total=20),
                headers={"Accept": "application/json"},
                allow_redirects=False,
            ) as response:
                if response.status in (401, 403):
                    raise PoiLookupError("poi_auth_required")
                if response.status == 404:
                    raise PoiLookupError("error_invalid_poi_id")
                if response.status != 200:
                    raise PoiLookupError("poi_unavailable")
                return await response.json()
        except (aiohttp.ClientError, TimeoutError, ValueError) as exc:
            raise PoiLookupError("poi_unavailable") from exc

    async def search(self, query):
        return search_results(await self._request(
            "/v8/search.json", {"query": query}
        ))

    async def by_id(self, poi_id):
        poi = normalize_poi(await self._request(f"/v9/pois/{int(poi_id)}.json"))
        if poi["poiID"] != int(poi_id):
            raise PoiLookupError("poi_response_invalid")
        return poi

    async def by_location(self, lat, lon):
        return normalize_poi(await self._request(
            "/v9/search/current_poi.json", {"lat": lat, "long": lon}
        ))
