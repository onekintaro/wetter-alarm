"""Optional developer-mode switch on real locations."""
from homeassistant.components.switch import SwitchEntity
from homeassistant.helpers.entity import EntityCategory
from .const import DOMAIN, WETTERALARM_COORDINATOR
from .simulation import DEVELOPER_MODE, SIMULATION
from .test_hubs import is_test, set_developer_mode


async def async_setup_entry(hass, entry, async_add_entities):
    if not is_test(entry):
        runtime = hass.data[DOMAIN][entry.entry_id]
        async_add_entities([DeveloperSwitch(entry, runtime)])


class DeveloperSwitch(SwitchEntity):
    _attr_has_entity_name = True
    _attr_translation_key = "developer_mode"
    _attr_entity_category = EntityCategory.CONFIG
    _attr_entity_registry_enabled_default = False
    _attr_should_poll = False

    def __init__(self, entry, runtime):
        self.entry = entry
        self.simulation = runtime[SIMULATION]
        coordinator = runtime[WETTERALARM_COORDINATOR]
        self._attr_unique_id = f"{coordinator._poi_id}_developer_mode"
        self._attr_device_info = coordinator.get_hub_device_info()

    @property
    def is_on(self):
        return bool(self.entry.options.get(DEVELOPER_MODE))

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        self.async_on_remove(self.simulation.listen(self.async_write_ha_state))

    async def async_turn_on(self, **kwargs):
        await set_developer_mode(self.hass, self.entry, True)

    async def async_turn_off(self, **kwargs):
        await set_developer_mode(self.hass, self.entry, False)
