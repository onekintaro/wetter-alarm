"""Standalone simulation tests (no Home Assistant runtime required)."""
import importlib.util
from pathlib import Path
import sys
import unittest
from unittest.mock import patch, Mock

path = Path(__file__).resolve().parents[1] / 'custom_components/wetter_alarm/simulation.py'
spec = importlib.util.spec_from_file_location('wa_simulation', path)
module = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = module
spec.loader.exec_module(module)
Simulation = module.Simulation

class SimulationTests(unittest.IsolatedAsyncioTestCase):
    async def test_disabled_by_default(self):
        with self.assertRaises(ValueError):
            Simulation().start('flood', 2, 15)

    async def test_isolation_and_clear_on_disable(self):
        a, b = Simulation(True), Simulation(True)
        a.start('flood', 3, 15)
        self.assertTrue(a.alert.has_alert)
        self.assertIsNone(b.alert)
        a.set_enabled(False)
        self.assertIsNone(a.alert)
        self.assertIsNone(a._timer)
        b.close()

    async def test_auto_expiry_and_replacement(self):
        simulation = Simulation(True)
        timer = Mock()
        loop = Mock()
        loop.call_later.return_value = timer
        with patch.object(module.asyncio, 'get_running_loop', return_value=loop):
            simulation.start('wind', 2, 10)
            simulation.start('snow', 1, 5)
            timer.cancel.assert_called()
            self.assertEqual(loop.call_later.call_args.args[0], 300)
            loop.call_later.call_args.args[1]()
            self.assertIsNone(simulation.alert)
            self.assertIsNone(simulation._timer)

    async def test_all_scenarios_and_listener(self):
        simulation = Simulation(True)
        listener = Mock()
        unsub = simulation.listen(listener)
        for scenario in module.SCENARIOS:
            simulation.start(scenario, 2, 1)
            self.assertEqual(
                simulation.alert.has_alert, scenario not in ('no_alerts', 'api_error')
            )
        self.assertEqual(listener.call_count, len(module.SCENARIOS))
        unsub()
        simulation.close()

    async def test_invalid_parameters(self):
        simulation = Simulation(True)
        for params in [
            ('bad', 2, 5),
            ('flood', 4, 5),
            ('flood', 2, 121),
            ('flood', 2, 0),
        ]:
            with self.assertRaises(ValueError):
                simulation.start(*params)
        self.assertIsNone(simulation.alert)

if __name__ == '__main__':
    unittest.main()
