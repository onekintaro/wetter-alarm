"""Opt-in network smoke test using fixed public example queries."""

import asyncio
import sys
import types
from pathlib import Path

import aiohttp

package = types.ModuleType("wetter_alarm")
package.__path__ = [str(Path(__file__).resolve().parents[1] / "custom_components/wetter_alarm")]
sys.modules.setdefault("wetter_alarm", package)

from wetter_alarm.poi_lookup import PoiLookup


async def main():
    async with aiohttp.ClientSession() as session:
        lookup = PoiLookup(session)
        for query in ("8051", "Bern"):
            matches = await lookup.search_locations(query)
            if not matches:
                raise AssertionError(f"No locations for public example {query}")
            print(f"GeoAdmin {query}: {len(matches)} usable results; first: {matches[0]}")
        poi = await lookup.by_location(matches[0]["lat"], matches[0]["lon"])
        print(f"Wetter-Alarm nearest POI: {poi['poiID']}, {poi['label_de']}")


if __name__ == "__main__":
    asyncio.run(main())
