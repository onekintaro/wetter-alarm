from __future__ import annotations
from .helpers.common.ContextEntry import ContextEntry

import json
from functools import lru_cache
from pathlib import Path
import voluptuous as vol
from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from .poi_lookup import PoiLookup, PoiLookupError, poi_label
from homeassistant.helpers.json import JSONEncoder
from homeassistant.helpers.selector import (
    SelectSelector,
    NumberSelector,
    TextSelector,
    LocationSelector,
    BooleanSelector
    )

from .options_flow import WetterAlarmOptionsFlowHandler
from .helpers.common.translate import load_translations
from .const import (
    DOMAIN,
    WA_PREFIXES
    )
from .helpers.const.options import Options as Opt
from .helpers.const.config import Config as Conf

from .helpers.flow.baseOptions import get_base_vars, get_base_schema, get_input_vars
from .helpers.flow.entityOptions import get_entity_vars, get_entity_schema, create_options

# Legacy snapshot search is retained, but not exposed in the beta by default.
USE_LEGACY_POI_SEARCH = False
# Enable native text search only once supported third-party authorization is available.
USE_NATIVE_POI_SEARCH = False

@lru_cache(maxsize=1)
def _load_pois():
    with Path(__file__).with_name("pois.json").open(encoding="utf-8") as file:
        return json.load(file)

class WetterAlarmConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_import(self, user_input):
        """Create a test-only config entry from an enabled real entry."""
        from .test_hubs import TEST_PARENT, is_test, test_entry_payload
        from .simulation import DEVELOPER_MODE
        parent = self.hass.config_entries.async_get_entry(user_input.get(TEST_PARENT, ""))
        if (
            not parent
            or parent.domain != DOMAIN
            or is_test(parent)
            or parent.disabled_by is not None
            or not parent.options.get(DEVELOPER_MODE)
        ):
            return self.async_abort(reason="developer_required")
        data, options = test_entry_payload(parent, user_input["name"])
        await self.async_set_unique_id("test-" + data["test_id"])
        return self.async_create_entry(title=user_input["name"], data=data, options=options)

    async def _async_pois(self):
        if not hasattr(self, "_pois"):
            self._pois = await self.hass.async_add_executor_job(_load_pois)
        return self._pois

    async def async_step_user(self, user_input=None):
        errors = {}

        if user_input is not None:
            self.context[Opt.Base.Language.LANGUAGE] = user_input[Opt.Base.Language.LANGUAGE]

            if user_input[Conf.POI.SET_BY] == Conf.POI.BY_ID:
                return await (self.async_step_enter_id() if USE_LEGACY_POI_SEARCH else self.async_step_live_id())
            elif user_input[Conf.POI.SET_BY] == Conf.POI.BY_SEARCH:
                if USE_LEGACY_POI_SEARCH:
                    return await self.async_step_search()
                if USE_NATIVE_POI_SEARCH:
                    return await self.async_step_live_search()
                return await self.async_step_geo_search()
            elif user_input[Conf.POI.SET_BY] == Conf.POI.BY_MAP:
                if not USE_LEGACY_POI_SEARCH:
                    return await self.async_step_live_map()

        data_options = [
            Conf.POI.BY_ID,
            Conf.POI.BY_SEARCH,
        ]
        if not USE_LEGACY_POI_SEARCH:
            data_options.append(Conf.POI.BY_MAP)
        data_schema=vol.Schema(
                {
                    vol.Required(
                        Opt.Base.Language.LANGUAGE,
                        default=Opt.Base.Language.DEFAULT
                    ): SelectSelector({
                        "options": list(Opt.Base.Language.LIST),
                        "custom_value": False,
                        "mode": "dropdown",
                        "translation_key": Opt.Base.Language.LANGUAGE
                    }),
                    vol.Required(
                        Conf.POI.SET_BY,
                        default=Conf.POI.BY_SEARCH
                    ): SelectSelector({
                        "options": list(data_options),
                        "custom_value": False,
                        "mode": "list",
                        "translation_key": Conf.POI.SET_BY
                    })
                }
            )

        return self.async_show_form(
            step_id="user",
            data_schema=data_schema,
            errors=errors,
            description_placeholders={
                "title": "title",
                "description": "description"
            }
        )

    def _live_lookup(self):
        return PoiLookup(async_get_clientsession(self.hass))

    async def async_step_live_id(self, user_input=None):
        errors = {}
        if user_input is not None:
            poi_id = int(user_input[Conf.POI.ID])
            if poi_id <= 0:
                errors["base"] = Conf.Errors.NO_POI_ID
            else:
                try:
                    self.context[Conf.POI.DATA] = await self._live_lookup().by_id(poi_id)
                    return await self.async_step_options()
                except PoiLookupError as exc:
                    errors["base"] = exc.reason
        return self.async_show_form(
            step_id="live_id",
            data_schema=vol.Schema({
                vol.Required(Conf.POI.ID): NumberSelector({
                    "min": 1, "max": 999999999, "step": 1, "mode": "box",
                })
            }),
            errors=errors,
        )

    async def async_step_geo_search(self, user_input=None):
        """Find Swiss locations through the public GeoAdmin search service."""
        errors = {}
        if user_input is not None:
            query = user_input[Conf.POI.SEARCH].strip()
            if len(query) < 2:
                errors["base"] = "poi_query_short"
            elif len(query) > 100 or len(query.split()) > 10:
                errors["base"] = "poi_query_long"
            else:
                try:
                    matches = await self._live_lookup().search_locations(query)
                    if matches:
                        self._geo_matches = matches
                        return await self.async_step_geo_select()
                    errors["base"] = Conf.Errors.NO_POI_FOUND
                except PoiLookupError as exc:
                    errors["base"] = exc.reason
        return self.async_show_form(
            step_id="geo_search",
            data_schema=vol.Schema({
                vol.Required(Conf.POI.SEARCH): TextSelector({}),
            }),
            errors=errors,
        )

    async def async_step_geo_select(self, user_input=None):
        """Resolve just one selected coordinate to a real Wetter-Alarm POI."""
        errors = {}
        matches = self._geo_matches
        if user_input is not None:
            value = user_input.get("geo_result")
            if value not in {str(i) for i in range(len(matches))}:
                errors["base"] = Conf.Errors.NO_POI_FOUND
            else:
                location = matches[int(value)]
                try:
                    poi = await self._live_lookup().by_location(
                        location["lat"], location["lon"]
                    )
                    self.context[Conf.POI.LIST] = [poi]
                    return await self.async_step_live_select()
                except PoiLookupError as exc:
                    errors["base"] = exc.reason
        return self.async_show_form(
            step_id="geo_select",
            data_schema=vol.Schema({
                vol.Required("geo_result"): SelectSelector({
                    "options": [
                        {"value": str(i), "label": result["label"]}
                        for i, result in enumerate(matches)
                    ],
                    "mode": "dropdown",
                    "custom_value": False,
                }),
            }),
            errors=errors,
        )

    async def async_step_live_search(self, user_input=None):
        errors = {}
        if user_input is not None:
            query = user_input[Conf.POI.SEARCH].strip()
            if len(query) < 2:
                errors["base"] = "poi_query_short"
            else:
                try:
                    matches = await self._live_lookup().search(query)
                    if matches:
                        self.context[Conf.POI.LIST] = matches
                        return await self.async_step_live_select()
                    errors["base"] = Conf.Errors.NO_POI_FOUND
                except PoiLookupError as exc:
                    errors["base"] = exc.reason
        return self.async_show_form(
            step_id="live_search",
            data_schema=vol.Schema({
                vol.Required(Conf.POI.SEARCH): TextSelector({}),
            }),
            errors=errors,
        )

    async def async_step_live_select(self, user_input=None):
        errors = {}
        matches = self.context[Conf.POI.LIST]
        lang = self.context[Opt.Base.Language.LANGUAGE]
        if user_input is not None:
            poi_id = int(user_input[Conf.POI.ID])
            if poi_id not in {poi["poiID"] for poi in matches}:
                errors["base"] = Conf.Errors.INVALID_POI_ID
            else:
                try:
                    self.context[Conf.POI.DATA] = await self._live_lookup().by_id(poi_id)
                    return await self.async_step_options()
                except PoiLookupError as exc:
                    errors["base"] = exc.reason
        return self.async_show_form(
            step_id="live_select",
            data_schema=vol.Schema({
                vol.Required(Conf.POI.ID): SelectSelector({
                    "options": [
                        {"value": str(poi["poiID"]), "label": poi_label(poi, lang)}
                        for poi in matches
                    ],
                    "mode": "dropdown",
                    "custom_value": False,
                }),
            }),
            errors=errors,
        )

    async def async_step_live_map(self, user_input=None):
        errors = {}
        if user_input is not None:
            location = user_input[Conf.POI.MAP]
            try:
                poi = await self._live_lookup().by_location(
                    location["latitude"], location["longitude"]
                )
                self.context[Conf.POI.LIST] = [poi]
                return await self.async_step_live_select()
            except PoiLookupError as exc:
                errors["base"] = exc.reason
        return self.async_show_form(
            step_id="live_map",
            data_schema=vol.Schema({
                vol.Required(Conf.POI.MAP, default={
                    "latitude": self.hass.config.latitude,
                    "longitude": self.hass.config.longitude,
                }): LocationSelector({}),
            }),
            errors=errors,
        )

    async def async_step_enter_id(self, user_input=None):
        errors = {}
        if user_input is not None:
            poi_id = user_input.get(Conf.POI.ID)
            poi = next((poi for poi in await self._async_pois() if poi['poiID'] == poi_id), None)

            if poi_id == 0:
                errors["base"] = Conf.Errors.NO_POI_ID
            elif poi:
                self.context[Conf.POI.DATA] = poi
                return await self.async_step_options()
            else:
                errors["base"] = Conf.Errors.INVALID_POI_ID

        data_schema = vol.Schema(
            {
                vol.Required(
                    Conf.POI.ID,
                    default=0
                ): NumberSelector({
                    "min": 0,
                    "max": 99999999,
                    "step": 1,
                    "mode": "box",
                })
            }
        )

        return self.async_show_form(
            step_id="enter_id",
            data_schema=data_schema,
            errors=errors,
            description_placeholders={
                "title": "title",
                "description": "description"
            }
        )

    async def async_step_search(self, user_input=None):
        errors = {}
        if user_input is not None:
            lang = self.context.get(Opt.Base.Language.LANGUAGE)
            lang_label = f"label_{lang}"
            lang_parent = f"parent_{lang_label}"
            poi_kind = user_input.get(Conf.POI.KIND)
            selected_canton = user_input.get(Conf.POI.CANTON)
            poi_search = user_input.get(Conf.POI.SEARCH, "").lower()
            matching_pois = []

            if selected_canton == "none" and poi_search == "":
                errors["base"] = Conf.Errors.NO_CANTON
            else:
                if selected_canton == "none" and poi_search != "":
                    for poi in await self._async_pois():
                        poi_name = poi[lang_label]
                        poi_parent_name = poi.get(lang_parent)
                        if poi_parent_name:
                            poi_name = f"{poi_parent_name}, {poi_name}"

                        if poi_search in poi_name.lower():
                            poi = {**poi, 'name': poi_name}
                            if poi_kind and poi['kind'] in poi_kind:
                                matching_pois.append(poi)
                else:
                    for poi in await self._async_pois():
                        if selected_canton == "other" and poi['canton'] is None:
                            poi_name = poi[lang_label]
                            poi_parent_name = poi.get(lang_parent)
                            if poi_parent_name:
                                poi_name = f"{poi_parent_name}, {poi_name}"

                            if poi_search in poi_name.lower():
                                poi = {**poi, 'name': poi_name}
                                if poi_kind and poi['kind'] in poi_kind:
                                    matching_pois.append(poi)

                        elif poi['canton'] == selected_canton:
                            poi_name = poi[lang_label]
                            poi_parent_name = poi.get(lang_parent)
                            if poi_parent_name:
                                poi_name = f"{poi_parent_name}, {poi_name}"

                            if poi_search in poi_name.lower():
                                poi = {**poi, 'name': poi_name}
                                if poi_kind and poi['kind'] in poi_kind:
                                    matching_pois.append(poi)


                self.context[Conf.POI.KIND] = poi_kind
                if len(matching_pois) == 1:
                    self.context[Conf.POI.DATA] = matching_pois[0]
                    return await self.async_step_options()
                elif len(matching_pois) > 1:
                    matching_pois.sort(key=lambda poi: poi['name'])
                    self.context[Conf.POI.LIST] = matching_pois
                    return await self.async_step_select_poi()
                else:
                    errors["base"] = Conf.Errors.NO_POI_FOUND


        data_schema = vol.Schema(
            {
                vol.Required(
                    Conf.POI.CANTON,
                    default="none"
                ): SelectSelector({
                    "options": list(Conf.POI.CANTONS),
                    "custom_value": False,
                    "mode": "dropdown",
                    "translation_key": Conf.POI.CANTON
                }),
                vol.Required(
                    Conf.POI.KIND,
                    default=Conf.POI.KINDS_DEFAULTS
                ): SelectSelector({
                    "options": list(Conf.POI.KINDS),
                    "multiple": True,
                    "custom_value": False,
                    "mode": "dropdown",
                    "translation_key": Conf.POI.KIND
                }),

                vol.Optional(
                    Conf.POI.SEARCH,
                    default=""
                ): TextSelector({})
            }
        )

        return self.async_show_form(
            step_id="search",
            data_schema=data_schema,
            errors=errors,
            description_placeholders={
                "title": "title",
                "description": "description"
            }
        )

    async def async_step_select_poi(self, user_input=None):
        errors = {}
        matching_pois = self.context.get(Conf.POI.LIST)
        lang = self.context.get(Opt.Base.Language.LANGUAGE)
        lang_label = f"label_{lang}"
        lang_parent = f"parent_{lang_label}"

        translations = await load_translations(lang)

        if user_input is not None and Conf.POI.ID in user_input:
            selected_poi_id = user_input.get(Conf.POI.ID)
            selected_poi = next(
                poi
                for poi in await self._async_pois()
                if poi['poiID'] == int(selected_poi_id)
            )
            self.context[Conf.POI.DATA] = selected_poi
            return await self.async_step_options()


        options = []
        for poi in matching_pois:
            poi_name = poi[lang_label]
            poi_parent_name = poi.get(lang_parent)
            if poi_parent_name:
                poi_name = f"{poi_parent_name}, {poi_name}"

            poi_kind_translated = translations.get("selector", {}).get(Conf.POI.KIND, {}).get("options", {}).get(poi['kind'], poi['kind'])
            options.append({"label": f"{poi_name} ({poi_kind_translated})", "value": str(poi['poiID'])})

        data_schema = vol.Schema(
            {
                vol.Required(
                    Conf.POI.ID
                ): SelectSelector({
                    "options": options,
                    "custom_value": False,
                    "mode": "dropdown",
                    "sort": True,
                    "translation_key": Conf.POI.ID
                })
            }
        )

        return self.async_show_form(
            step_id="select_poi",
            data_schema=data_schema,
            errors=errors,
            description_placeholders={
                "title": "title",
                "description": "description"
            }
        )

    # TODO: Implement this function correctly
    async def async_step_map(self, user_input=None):
        errors = {}
        if user_input is not None:
            # Hier kannst du die Benutzereingaben verarbeiten und passende POIs finden
            location = user_input.get(Conf.POI.MAP)
            radius = location.get("radius")
            lat = location.get("latitude")
            lon = location.get("longitude")

            # Implementiere die Logik, um POIs basierend auf der Karte zu finden
            matching_pois = [
                poi for poi in await self._async_pois()
                if self._is_within_radius(poi['lat'], poi['long'], lat, lon, radius)
            ]

            if len(matching_pois) == 1:
                self.context[Conf.POI.DATA] = matching_pois[0]
                return await self.async_step_options()
            elif len(matching_pois) > 1:
                self.context[Conf.POI.LIST] = matching_pois
                return await self.async_step_select_poi()
            else:
                errors["base"] = Conf.Errors.NO_POI_FOUND

        data_schema = vol.Schema(
            {
                vol.Required(
                    Conf.POI.MAP
                ): LocationSelector({
                    "radius": True,
                })
            }
        )

        return self.async_show_form(
            step_id="map",
            data_schema=data_schema,
            errors=errors,
            description_placeholders={
                "title": "title",
                "description": "description"
            }
        )


    async def async_step_options(self, user_input=None):

        poi_data = self.context.get(Conf.POI.DATA)
        lang = self.context.get(Opt.Base.Language.LANGUAGE)
        lang_label = f"label_{lang}"
        lang_parent = f"parent_{lang_label}"

        poi_name = poi_data.get(lang_label)
        poi_parent_name = poi_data.get(lang_parent)
        if poi_parent_name:
            poi_name = f"{poi_parent_name}, {poi_name}"

        region = poi_data.get('canton') or poi_data.get('country_code')
        poi_name_full = f"{WA_PREFIXES[lang]}{poi_name}"
        if region:
            poi_name_full += f" ({region})"

        options = {
            Opt.Base.POI.NAME: poi_name_full,
            Opt.Base.POI.NAME_SHORT: poi_name,
            Opt.Base.Language.LANGUAGE: lang,
            Opt.Base.Options.IS_CONFIGURED: False,
        }

        data = {
            Conf.POI.ID: poi_data.get("poiID"),
            Conf.POI.DATA: poi_data
        }

        self.context['entry_data'] = data
        self.context['entry_options'] = options

        return await self.async_step_base()

    #! Options Configuration
    async def async_step_base(self, user_input=None):
        errors = {}

        base_vars = self.context['entry_options']
        if user_input is not None:
            self.context['entry_options'] = get_input_vars(user_input)
            return await self.async_step_entitys()

        data_schema = get_base_schema(base_vars, False)

        return self.async_show_form(
            step_id="base",
            data_schema=data_schema,
            errors=errors,
        )

    async def async_step_entitys(self, user_input=None):
        errors = {}

        getOptions = self.context['entry_options']

        if user_input is not None:
            data = self.context['entry_data']
            options = create_options(getOptions, user_input)
            options[Opt.Base.BASE_CONFIG][Opt.Base.Language.LANGUAGE] = self.context.get(Opt.Base.Language.LANGUAGE)
            poi_name_full = options[Opt.Base.BASE_CONFIG][Opt.Base.POI.NAME]
            # Existing entries may predate unique IDs. Check their POI data too.
            poi_id = str(data[Conf.POI.ID])
            await self.async_set_unique_id(poi_id)
            self._abort_if_unique_id_configured()
            for entry in self._async_current_entries():
                if not entry.data.get("test_parent") and str(entry.data.get(Conf.POI.ID)) == poi_id:
                    return self.async_abort(reason="already_configured")
            return self.async_create_entry(
                title=poi_name_full,
                data=data,
                options=options,
                #unique_id=f"{poi_data.get('kind')}_{poi_data.get('poiID')}"
            )


        entity_vars = get_entity_vars(getOptions, True)
        data_schema = get_entity_schema(entity_vars)

        return self.async_show_form(
            step_id="entitys",
            data_schema=data_schema,
            errors=errors,
        )


    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return WetterAlarmOptionsFlowHandler()
