"""Standalone tests for test hub policy, synthetic data and environment isolation."""
import sys
import types
from pathlib import Path
from datetime import datetime, timezone
from types import SimpleNamespace as NS
import unittest
from unittest.mock import AsyncMock, Mock, call
package = types.ModuleType('wetter_alarm')

package.__path__ = [
    str(Path(__file__).resolve().parents[1] / 'custom_components/wetter_alarm')
]
sys.modules.setdefault('wetter_alarm', package)
from wetter_alarm.test_hubs import (
    mock_payload,
    parent_enabled,
    children,
    add_test_hub,
    set_developer_mode,
    remove_simulation_entities,
    WEATHER_CONDITIONS,
    TEST_PARENT,
)
from wetter_alarm.simulation import Simulation
from wetter_alarm.client import WetterAlarmApiClient

def entry(id, test=False, enabled=False, environment='mock', name=None, parent='p'):
    return NS(
        entry_id=id,
        domain='wetter_alarm',
        disabled_by=None,
        title=name or id,
        data={
            'poi_id': 143621,
            **({TEST_PARENT: parent, 'test_id': id} if test else {}),
        },
        options={'developer_mode': enabled, 'api_environment': environment},
    )

def context(*entries):
    manager = NS(
        async_entries=lambda domain: list(entries),
        async_get_entry=lambda id: next(
            (e for e in entries if e.entry_id == id), None
        ),
        async_reload=AsyncMock(),
        flow=NS(async_init=AsyncMock(return_value={'type': 'create_entry'})),
    )
    manager.async_update_entry = lambda e, **kwargs: setattr(e, 'options', kwargs['options'])
    return NS(config_entries=manager, data={'wetter_alarm': {}})

class TestHubs(unittest.IsolatedAsyncioTestCase):

    def test_production_cannot_switch_hosts(self):
        for env in ('mock', 'development', 'staging', 'production'):
            client = WetterAlarmApiClient(entry('p', environment=env))
            self.assertEqual(client.environment, 'production')
            self.assertEqual(
                client.poi_url, 'https://my.wetteralarm.ch/v8/pois/143621.json'
            )

    def test_mock_has_no_remote_host(self):
        self.assertIsNone(WetterAlarmApiClient(entry('t', test=True)).base_url)
        self.assertIsNone(WetterAlarmApiClient(entry('t', test=True)).poi_url)

    def test_test_environment_hosts(self):
        for env, host in [
            ('development', 'dev.my.wetteralarm.ch'),
            ('staging', 'sta.my.wetteralarm.ch'),
            ('production', 'my.wetteralarm.ch'),
        ]:
            self.assertEqual(
                WetterAlarmApiClient(entry('t', test=True, environment=env)).poi_url,
                f'https://{host}/v8/pois/143621.json',
            )

    def test_parent_gate(self):
        p, t = (entry('p'), entry('t', test=True))
        h = context(p, t)
        self.assertFalse(parent_enabled(h, t))
        p.options['developer_mode'] = True
        self.assertTrue(parent_enabled(h, t))
        p.disabled_by = 'user'
        self.assertFalse(parent_enabled(h, t))
        self.assertFalse(parent_enabled(context(t), t))

    async def test_add_requires_developer_mode(self):
        p = entry('p')
        h = context(p)
        with self.assertRaises(ValueError):
            await add_test_hub(h, p)
        h.config_entries.flow.async_init.assert_not_called()

    async def test_add_next_available_name_and_parent(self):
        p = entry('p', enabled=True)
        t = entry('t', test=True, name='Test-Hub 1')
        h = context(p, t)
        await add_test_hub(h, p)
        self.assertEqual(
            h.config_entries.flow.async_init.await_args.kwargs['data'],
            {TEST_PARENT: 'p', 'name': 'Test-Hub 2'},
        )
        await add_test_hub(h, p, 'Lab')
        self.assertEqual(
            h.config_entries.flow.async_init.await_args.kwargs['data']['name'],
            '[TEST] Lab',
        )

    async def test_toggle_only_owned_children_and_preserve_entries(self):
        p, t, other, foreign = (
            entry('p', enabled=True),
            entry('t', test=True),
            entry('other'),
            entry('foreign', test=True, parent='other'),
        )
        h = context(p, t, other, foreign)
        sim = Simulation(True)
        sim.start('flood', 2, 10)
        h.data['wetter_alarm']['p'] = {'simulation': sim}
        await set_developer_mode(h, p, False)
        self.assertFalse(p.options['developer_mode'])
        self.assertIsNone(sim.alert)
        self.assertEqual(
            h.config_entries.async_reload.await_args_list,
            [call('t'), call('p')],
        )
        self.assertEqual(children(h, p), [t])
        await set_developer_mode(h, p, True)
        self.assertEqual(h.config_entries.async_reload.await_count, 4)
        self.assertTrue(sim.enabled)

    def test_remove_only_owned_simulation_entities(self):
        parent = entry('p')
        registry = Mock()
        registry.async_get_entity_id.side_effect = ['sensor.test', 'calendar.test']
        registry.async_get.side_effect = [
            NS(config_entry_id='p'),
            NS(config_entry_id='other'),
        ]
        remove_simulation_entities(registry, parent)
        self.assertEqual(
            registry.async_get_entity_id.call_args_list,
            [
                call('sensor', 'wetter_alarm', '143621_developer_simulation'),
                call('calendar', 'wetter_alarm', '143621_developer_simulation_calendar'),
            ],
        )
        registry.async_remove.assert_called_once_with('sensor.test')

    def test_cleanup_when_no_simulation_entities_exist(self):
        registry = Mock()
        registry.async_get_entity_id.return_value = None
        remove_simulation_entities(registry, entry('p'))
        registry.async_remove.assert_not_called()

    def test_cleanup_never_touches_test_hub_registry(self):
        registry = Mock()
        remove_simulation_entities(registry, entry('t', test=True))
        registry.async_get_entity_id.assert_not_called()

    async def test_weather_and_alerts_parse_independently(self):
        a, b = (Simulation(True), Simulation(True))
        a.start('flood', 3, 10)
        c = WetterAlarmApiClient(entry('t', test=True))
        now = datetime.now(timezone.utc)
        poi, alarms = mock_payload(143621, 'Test-Hub 1', a, 'snowy', -5, now)
        other, empty = mock_payload(143621, 'Test-Hub 2', b, 'sunny', 20, now)
        self.assertEqual(c.parse_weather(poi)['current_temperature'], -5)
        self.assertEqual(c.parse_weather(other)['current_temperature'], 20)
        self.assertEqual(c.parse_alerts(alarms)['alert_list'][0]['warn_code'], 'flood')
        self.assertEqual(c.parse_alerts(alarms)['alert_list'][0]['priority'], 3)
        self.assertFalse(c.parse_alerts(empty)['has_alerts'])
        self.assertEqual(len(c.parse_weather(poi)['hour_forecasts']), 48)
        a.close()
        b.close()

    async def test_all_weather_conditions(self):
        simulation = Simulation(True)
        c = WetterAlarmApiClient(entry('t', test=True))
        for condition in WEATHER_CONDITIONS:
            poi, _ = mock_payload(143621, 'Test', simulation, condition)
            self.assertNotEqual(c.parse_weather(poi)['current_condition'], 'unknown')
        simulation.close()

    async def test_listener_unsubscribe_after_close(self):
        sim = Simulation(True)
        unsub = sim.listen(Mock())
        sim.close()
        unsub()
        unsub()
