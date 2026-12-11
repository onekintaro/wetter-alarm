from .helpers.common.ContextEntry import ContextEntry
from homeassistant import config_entries
from homeassistant.core import callback
import voluptuous as vol
from homeassistant.helpers.selector import (
    SelectSelector,
    NumberSelector,
    TextSelector,
    BooleanSelector,
)
from .const import DOMAIN
from .helpers.const.options import Options as Opt
from .helpers.flow.baseOptions import get_base_vars, get_base_schema, get_input_vars
from .helpers.flow.entityOptions import get_entity_vars, get_entity_schema, create_options


from .simulation import DEVELOPER_MODE
from .test_hubs import (
    API_ENVIRONMENT,
    DEBUG_LOGGING,
    ENVIRONMENTS,
    is_test,
    parent_enabled,
    children,
    add_test_hub,
    set_developer_mode,
)

Base = Opt.Base
Entity = Opt.Entity

class WetterAlarmOptionsFlowHandler(config_entries.OptionsFlowWithReload):

    async def async_step_init(self, user_input=None):
        # Preserve the initial two-step configuration wizard.
        if not self.config_entry.options.get(Base.BASE_CONFIG, {}).get(Base.Options.IS_CONFIGURED):
            return await self.async_step_base()
        menu = ["base", "entitys", "api"]
        if not is_test(self.config_entry):
            menu.append("developer")
            if self.config_entry.options.get(DEVELOPER_MODE):
                menu.extend(
                    ["add_test_hub", "remove_test_hub"]
                    if children(self.hass, self.config_entry)
                    else ["add_test_hub"]
                )
        return self.async_show_menu(step_id="init", menu_options=menu)

    async def async_step_api(self, user_input=None):
        entry = self.config_entry
        test = is_test(entry)
        schema = {
            vol.Required(
                DEBUG_LOGGING, default=entry.options.get(DEBUG_LOGGING, False)
            ): BooleanSelector(),
        }
        if test and parent_enabled(self.hass, entry):
            schema[
                vol.Required(
                    API_ENVIRONMENT, default=entry.options.get(API_ENVIRONMENT, "mock")
                )
            ] = SelectSelector(
                {
                    "options": list(ENVIRONMENTS),
                    "translation_key": "api_environment",
                    "mode": "dropdown",
                }
            )
        if user_input is not None:
            return self.async_create_entry(title="", data={**entry.options, **user_input})
        from .const import WETTERALARM_COORDINATOR
        runtime = self.hass.data.get(DOMAIN, {}).get(entry.entry_id, {})
        coordinator = runtime.get(WETTERALARM_COORDINATOR)
        environment = entry.options.get(API_ENVIRONMENT, "mock") if test else "production"
        return self.async_show_form(
            step_id="api",
            data_schema=vol.Schema(schema),
            description_placeholders={
                "host": ENVIRONMENTS.get(environment) or "Mock (local)",
                "last_update": (
                    coordinator.last_update.isoformat()
                    if coordinator and coordinator.last_update
                    else "—"
                ),
                "poi_id": str(entry.data.get("poi_id", "—")),
            },
        )

    async def async_step_add_test_hub(self, user_input=None):
        errors = {}
        if not self.config_entry.options.get(DEVELOPER_MODE) or is_test(self.config_entry):
            return self.async_abort(reason="developer_required")
        if user_input is not None:
            try:
                await add_test_hub(self.hass, self.config_entry, user_input.get("name"))
                return self.async_create_entry(title="", data=dict(self.config_entry.options))
            except ValueError:
                errors["base"] = "test_hub_create_failed"
        return self.async_show_form(
            step_id="add_test_hub",
            data_schema=vol.Schema({vol.Optional("name"): TextSelector()}),
            errors=errors,
        )

    async def async_step_remove_test_hub(self, user_input=None):
        entries = children(self.hass, self.config_entry)
        if is_test(self.config_entry) or not self.config_entry.options.get(DEVELOPER_MODE):
            return self.async_abort(reason="developer_required")
        if not entries:
            return self.async_abort(reason="no_test_hubs")
        if (
            user_input is not None
            and user_input["config_entry_id"] in {e.entry_id for e in entries}
        ):
            await self.hass.config_entries.async_remove(user_input["config_entry_id"])
            return self.async_create_entry(title="", data=dict(self.config_entry.options))
        return self.async_show_form(
            step_id="remove_test_hub",
            data_schema=vol.Schema(
                {
                    vol.Required("config_entry_id"): SelectSelector(
                        {
                            "options": [
                                {"label": e.title, "value": e.entry_id}
                                for e in entries
                            ]
                        }
                    ),
                }
            ),
        )

    async def async_step_developer(self, user_input=None):
        if user_input is not None:
            await set_developer_mode(self.hass, self.config_entry, user_input[DEVELOPER_MODE])
            return self.async_create_entry(title="", data=dict(self.config_entry.options))
        return self.async_show_form(
            step_id="developer",
            data_schema=vol.Schema(
                {
                    vol.Required(
                        DEVELOPER_MODE,
                        default=self.config_entry.options.get(DEVELOPER_MODE, False),
                    ): BooleanSelector(),
                }
            ),
        )

    async def async_step_base(self, user_input=None):
        errors = {}

        if user_input is not None:
            base_config = get_input_vars(user_input)
            if is_test(self.config_entry):
                for key in (Base.POI.NAME, Base.POI.NAME_SHORT):
                    name = base_config.get(key) or self.config_entry.title
                    if not name.startswith(("Test-Hub ", "[TEST] ")):
                        name = f"[TEST] {name}"
                    base_config[key] = name
            if self.config_entry.options.get(Base.BASE_CONFIG, {}).get(Base.Options.IS_CONFIGURED):
                base_config = {**self.config_entry.options[Base.BASE_CONFIG], **base_config}
                self.hass.config_entries.async_update_entry(
                    self.config_entry, title=base_config.get(Base.POI.NAME)
                )
                return self.async_create_entry(
                    title="",
                    data={**self.config_entry.options, Base.BASE_CONFIG: base_config},
                )
            self.context[Base.BASE_CONFIG] = base_config
            return await self.async_step_entitys()

        base_vars = get_base_vars(self.config_entry)
        data_schema = get_base_schema(base_vars)

        return self.async_show_form(
            step_id="base",
            data_schema=data_schema,
            errors=errors,
        )

    async def async_step_entitys(self, user_input=None):
        errors = {}

        base_config = dict(
            self.context.get(
                Base.BASE_CONFIG, self.config_entry.options.get(Base.BASE_CONFIG, {})
            )
        )

        if user_input is not None:
            poi_name_new = base_config.get(Base.POI.NAME)
            options = {**self.config_entry.options, **create_options(base_config, user_input)}

            self.hass.config_entries.async_update_entry(
                self.config_entry, title=poi_name_new
            )

            return self.async_create_entry(
                title="",
                data=options,
                #unique_id=f"{poi_data.get('kind')}_{poi_data.get('poiID')}"
            )



        entity_vars = get_entity_vars(self.config_entry)
        data_schema = get_entity_schema(entity_vars)

        return self.async_show_form(
            step_id="entitys",
            data_schema=data_schema,
            errors=errors,
        )

