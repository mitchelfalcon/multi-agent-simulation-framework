"""Laboratorio local de Manny. Solo utiliza la biblioteca estándar."""
import argparse
import asyncio
import json
import math
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

PROFILES = {"local": (0.82, 0.13), "vps": (0.91, 0.06), "cloud": (0.95, 0.03)}
CASES = {
    "safe": ("t101-mvp", "prepare_prototype", 0.16, 0.93),
    "approval": ("t204-rev", "research_summary", 0.42, 0.86),
    "blocked": ("t309-blk", "run_diagnostic", 0.84, 0.51),
}


def sample(key, trials, seed):
    """Mismo generador congruencial de 32 bits que en la interfaz."""
    if not 1 <= trials <= 1_000_000 or not 0 <= seed < 2**32:
        raise ValueError("Corridas o semilla fuera del intervalo")
    success = adjust = 0
    good, review = PROFILES[key]
    state = seed
    for _ in range(trials):
        state = (1664525 * state + 1013904223) % 2**32
        u = state / 2**32
        if u < good:
            success += 1
        elif u < good + review:
            adjust += 1
    return dict(key=key, trials=trials, seed=seed, success=success,
                adjust=adjust, extra=trials-success-adjust)


def costs(key, tasks, local):
    if not 1 <= tasks <= 1_000_000 or not 0 <= local <= 100:
        raise ValueError("Volumen o porcentaje inválido")
    f = (100 - local) / 100
    def rnd(value):
        return math.floor(value + 0.5)
    if key == "local":
        low = rnd(tasks*f*0.002)
        high = max(5, rnd(low+5+tasks*0.0004))
    elif key == "vps":
        low = rnd(15+(tasks/1000)*1.4+f*10)
        high = rnd(low+18+(tasks/1000)*1.8)
    elif key == "cloud":
        low = rnd(500+(tasks/1000)*28+f*450)
        high = rnd(low*1.65)
    else:
        raise ValueError(key)
    return {"mensual_usd": [low, high], "anual_usd": [12*low, 12*high]}


async def pipeline(case, decision="wait", ready=True):
    """Cinco trabajadores con colas. Únicamente generan eventos en memoria."""
    if decision not in ("wait", "approve", "reject"):
        raise ValueError(decision)
    uid, action, risk, confidence = CASES[case]
    queues = [asyncio.Queue(maxsize=1) for _ in range(6)]
    events = []
    async def worker(i):
        task = await queues[i].get()
        if i == 0:
            task["action"] = action
            status = "ROUTED"
        elif i == 1:
            task["clean_objective"] = task["action"].replace("_", " ")
            status = "INGESTED"
        elif i == 2:
            task.update(risk_score=risk, confidence=confidence)
            status = "ANALYZED"
        elif i == 3:
            task["resources_ready"] = ready and action in {v[1] for v in CASES.values()}
            status = "VERIFIED" if task["resources_ready"] else "UNAVAILABLE"
        else:
            if not task["resources_ready"]:
                status = "FAILED"
            elif risk > .65 or confidence < .60:
                status = "REJECTED"
            elif case == "approval":
                status = {"wait": "AWAITING_APPROVAL", "approve": "COMPLETED",
                          "reject": "REJECTED"}[decision]
            else:
                status = "COMPLETED"
            task["simulated_action"] = action if status == "COMPLETED" else None
        task["status"] = status
        events.append({"agent": f"A{i+1}", **task})
        await queues[i+1].put(task)
    await queues[0].put({"task_id": uid})
    await asyncio.gather(*(worker(i) for i in range(5)))
    return events


def serve(port):
    root = Path(__file__).resolve().parent / "docs"
    handler = partial(SimpleHTTPRequestHandler, directory=str(root))
    with ThreadingHTTPServer(("127.0.0.1", port), handler) as server:
        print(f"Abre http://127.0.0.1:{server.server_port}/  |  Ctrl+C para salir", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--serve", action="store_true", help="Servir el panel en localhost")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--tasks", type=int, default=600)
    parser.add_argument("--local", type=int, default=85, help="Porcentaje local")
    parser.add_argument("--trials", type=int, default=2000)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--decision", choices=["wait", "approve", "reject"], default="wait")
    parser.add_argument("--out", type=Path, help="Guardar informe JSON")
    args = parser.parse_args()
    if args.serve:
        if not 0 <= args.port <= 65535:
            parser.error("Puerto inválido")
        return serve(args.port)
    try:
        report = {"tasks": args.tasks, "local_pct": args.local,
                  "costs": {k: costs(k, args.tasks, args.local) for k in PROFILES},
                  "montecarlo": [sample(k, args.trials, args.seed) for k in PROFILES],
                  "flows": {k: asyncio.run(pipeline(k, args.decision)) for k in CASES}}
    except ValueError as exc:
        parser.error(str(exc))
    data = json.dumps(report, indent=2)
    if args.out:
        args.out.write_text(data+"\n", encoding="utf-8")
    else:
        print(data)


if __name__ == "__main__":
    main()
