import json
import unittest
from unittest.mock import Mock
from urllib.error import URLError

from piloto_ollama import ACTIONS, MODEL, run


class Piloto(unittest.TestCase):
    def test_demo_sin_red(self):
        api = Mock()
        self.assertEqual(run("demo", api)["correctos"], 4)
        api.assert_not_called()

    def test_errores(self):
        for exc, code in [(URLError("sin servicio"), "SIN_CONEXION"),
                          (TimeoutError(), "TIEMPO_AGOTADO"), (ValueError(), "API_INVALIDA")]:
            r = run("real", Mock(side_effect=exc))
            self.assertTrue(r["error"].startswith(code))
            self.assertEqual(r["salida"], 2)

    def test_modelo_ausente(self):
        api = Mock(side_effect=[{"version":"test"}, {"models":[]}])
        self.assertIn("MODELO_AUSENTE", run("real", api)["error"])

    def test_contrato_chat(self):
        for valid in (True, False):
            replies = [{"version":"test"}, {"models":[{"name":MODEL}]}]
            for action in ACTIONS:
                replies.append({"done":True, "message":{"content":json.dumps({"action":action})}})
            if not valid:
                replies[-1]["done_reason"] = "length"
            api = Mock(side_effect=replies)
            r = run("real", api)
            self.assertEqual(r["salida"], 0 if valid else 1)
            self.assertEqual(api.call_count, 5)
            self.assertEqual(api.call_args.args[1]["keep_alive"], 0)
