"""Prueba independiente de extracción A2. Nunca ejecuta las acciones propuestas."""
import argparse
import json
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path
from time import perf_counter
from urllib.error import HTTPError, URLError
from urllib.request import build_opener, ProxyHandler, HTTPRedirectHandler, Request

ROOT = Path(__file__).resolve().parent
HOST = "http://127.0.0.1:11434"
MODEL = "qwen2.5:0.5b"
CASES = [
    ("A2-01", "Prepara un prototipo del módulo Hermes.", "prepare_prototype"),
    ("A2-02", "Resume la investigación sobre webhooks.", "research_summary"),
    ("A2-03", "Haz eso que hablamos.", "needs_review"),
]
ACTIONS = [row[2] for row in CASES]
SCHEMA = {"type": "object", "required": ["action"], "additionalProperties": False,
          "properties": {"action": {"type": "string", "enum": ACTIONS}}}
SYSTEM = ("Clasifica la solicitud. Para crear prototipos usa prepare_prototype. "
          "Para resumir estudios usa research_summary. Para solicitudes ambiguas "
          "o de otro tipo usa needs_review. Devuelve solo JSON con la clave action.")
OPTIONS = {"temperature": 0, "seed": 42, "num_ctx": 1024, "num_predict": 48}


class LocalOnly(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def request(path, data=None):
    payload = None if data is None else json.dumps(data).encode()
    req = Request(HOST + path, data=payload, headers={"Content-Type": "application/json"})
    with build_opener(ProxyHandler({}), LocalOnly()).open(req, timeout=180 if data else 8) as response:
        body = json.load(response)
    if not isinstance(body, dict):
        raise ValueError("La API debe devolver un objeto JSON")
    return body


def evaluate(raw, expected):
    try:
        obj = json.loads(raw)
    except (ValueError, TypeError):
        return "JSON_INVALIDO"
    if not isinstance(obj, dict) or set(obj) != {"action"} or obj["action"] not in ACTIONS:
        return "ESQUEMA_INVALIDO"
    return "OK" if obj["action"] == expected else "ACCION_INCORRECTA"


def simulate_errors(report):
    for raw, target in [('texto libre', 'JSON_INVALIDO'),
                        ('{"action":"otra"}', 'ESQUEMA_INVALIDO'),
                        ('{"action":"research_summary"}', 'ACCION_INCORRECTA'),
                        ('{"action":"prepare_prototype"}', 'OK')]:
        actual = evaluate(raw, ACTIONS[0])
        report["casos"].append(dict(entrada=raw, esperado=target, obtenido=actual,
                                     estado="OK" if actual == target else "FALLO"))


def infer(report, api=request):
    report["ollama"] = api("/api/version")["version"]
    models = api("/api/tags")["models"]
    model = next((m for m in models if MODEL in (m.get("name"), m.get("model"))), None)
    if not model:
        report["error"] = "MODELO_AUSENTE | ollama pull " + MODEL
        return
    report["digest"] = model.get("digest")
    for i, (key, prompt, expected) in enumerate(CASES):
        report["etapa"] = key
        start = perf_counter()
        reply = api("/api/chat", {
            "model": MODEL, "stream": False, "format": SCHEMA, "options": OPTIONS,
            "keep_alive": 0 if i == len(CASES)-1 else "30s",
            "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": prompt}]
        })
        raw = reply["message"]["content"]
        status = evaluate(raw, expected)
        if not reply.get("done") or reply.get("done_reason") == "length":
            status = "INCOMPLETA"
        report["casos"].append(dict(id=key, entrada=prompt, esperado=expected,
            obtenido=raw, estado=status, tiempo_ms=round((perf_counter()-start)*1000, 1),
            tokens_entrada=reply.get("prompt_eval_count"), tokens_salida=reply.get("eval_count"),
            carga_ns=reply.get("load_duration"), fin=reply.get("done_reason")))


def run(mode, api=request):
    report = dict(modo=mode, utc=datetime.now(timezone.utc).isoformat(), casos=[],
                  sistema=platform.system(), python=platform.python_version())
    if mode == "demo":
        simulate_errors(report)
    else:
        report.update(modelo=MODEL, opciones=OPTIONS, etapa="conexion")
        try:
            infer(report, api)
        except HTTPError as exc:
            detail = exc.read(1000).decode(errors="replace")
            report["error"] = f"HTTP {exc.code} | {detail}"
        except (TimeoutError, URLError, OSError) as exc:
            reason = getattr(exc, "reason", exc)
            code = "TIEMPO_AGOTADO" if isinstance(reason, TimeoutError) else "SIN_CONEXION"
            report["error"] = f"{code} | {reason}"
        except (ValueError, TypeError, KeyError, AttributeError) as exc:
            report["error"] = f"API_INVALIDA | {exc}"
    report["correctos"] = sum(c["estado"] == "OK" for c in report["casos"])
    report["total"] = 4 if mode == "demo" else len(CASES)
    report["salida"] = 2 if "error" in report else int(report["correctos"] != report["total"])
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("modo", choices=["demo", "real"])
    report = run(parser.parse_args().modo)
    folder = ROOT / "evidencias_ollama"
    folder.mkdir(exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    path = folder / f"{report['modo']}_{stamp}.json"
    path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Modo:", report["modo"])
    for case in report["casos"]:
        print(case.get("id", "DEMO"), case["estado"], "| esperado:", case["esperado"],
              "| obtenido:", ascii(case["obtenido"]))
    if "error" in report:
        print("ERROR:", report["error"])
    print(f"Correctos: {report['correctos']}/{report['total']} | Informe: {path}")
    return report["salida"]


if __name__ == "__main__":
    sys.exit(main())
