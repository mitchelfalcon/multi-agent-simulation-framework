import asyncio
import unittest
from simulador import costs, sample, pipeline, PROFILES


class Laboratorio(unittest.TestCase):
    def test_costos(self):
        for key, expected in zip(PROFILES, [[0, 5], [17, 36], [584, 964]]):
            self.assertEqual(costs(key, 600, 85)["mensual_usd"], expected)
        self.assertEqual(costs("vps", 10000, 85)["anual_usd"], [372, 804])

    def test_semilla(self):
        for key, expected in zip(PROFILES, [(1634,247,119),(1816,111,73),(1881,70,49)]):
            r = sample(key, 2000, 42)
            self.assertEqual((r["success"],r["adjust"],r["extra"]),expected)

    def test_limites(self):
        for args in [("vps",0,42),("cloud",100,-1),("local",100,2**32)]:
            self.assertRaises(ValueError, sample, *args)
        self.assertRaises(ValueError, costs, "local", 10, 101)

    def test_flujos(self):
        for case, decision, status in [
            ("safe","wait","COMPLETED"), ("blocked","approve","REJECTED"),
            ("approval","wait","AWAITING_APPROVAL"), ("approval","reject","REJECTED"),
            ("approval","approve","COMPLETED")]:
            events = asyncio.run(pipeline(case, decision))
            self.assertEqual(len(events), 5)
            self.assertEqual(events[-1]["status"], status)
            self.assertEqual(bool(events[-1]["simulated_action"]), status=="COMPLETED")

    def test_recursos(self):
        self.assertEqual(asyncio.run(pipeline("safe", ready=False))[-1]["status"], "FAILED")
