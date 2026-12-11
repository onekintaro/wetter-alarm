"""Read bundled translations independently of the working directory."""
import json
from pathlib import Path
import aiofiles

async def load_translations(lang):
    if lang not in ("de", "en", "fr", "it"):
        return {}
    path = Path(__file__).resolve().parents[2] / "translations" / f"{lang}.json"
    try:
        async with aiofiles.open(path, encoding="utf-8") as file:
            return json.loads(await file.read())
    except FileNotFoundError:
        return {}
