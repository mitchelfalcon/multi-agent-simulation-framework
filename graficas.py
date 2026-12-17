"""Valida las evidencias y genera los SVG del README sin instalar paquetes."""
import csv
import hashlib
import json
from html import escape
from pathlib import Path

from simulador import PROFILES, costs, sample

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "resultados"
OUT = ROOT / "docs" / "figuras"
NAMES = ["Local", "VPS híbrido", "Nube"]
INK, MUTED = "#112C48", "#435C74"
COLORS = ["#00776C", "#3155C4", "#AD490B"]


def read_csv(name):
    with (DATA / name).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def validate():
    records = read_csv("SHA256.csv")
    files = {r["Path"].replace(chr(92), "/").split("/")[-1]: r["Hash"].lower()
             for r in records}
    if set(files) != {"montecarlo_1M.csv", "simulacion_1M.json"} or len(records) != 2:
        raise ValueError("Manifiesto inesperado")
    for name, expected in files.items():
        if hashlib.sha256((DATA / name).read_bytes()).hexdigest() != expected:
            raise ValueError("Huella distinta en " + name)
    report = json.loads((DATA / "simulacion_1M.json").read_text(encoding="utf-8-sig"))
    rows = [{k: v if k == "key" else int(v) for k, v in row.items()}
            for row in read_csv("montecarlo_1M.csv")]
    if rows != report["montecarlo"] or rows != [sample(k, 1000000, 42) for k in PROFILES]:
        raise ValueError("Diferencia entre CSV, JSON o repetición de Monte Carlo")
    if (report["tasks"], report["local_pct"]) != (600, 85) or any(
            report["costs"][k] != costs(k, 600, 85) for k in PROFILES):
        raise ValueError("Revisar los parámetros de costos")
    return rows


class Chart:
    def __init__(self, title, subtitle):
        self.parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="410" viewBox="0 0 1000 410">',
                      f'<title>{escape(title)}</title><desc>{escape(subtitle)}</desc>']
        self.rect(0, 0, 1000, 410, "#EAF0F7", 22)
        self.rect(36, 107, 934, 275, "#D4DEEA", 18)
        self.rect(30, 101, 934, 275, "#FFFFFF", 18)
        self.text(42, 46, title, 29, INK, bold=True)
        self.text(42, 77, subtitle, 18)

    def rect(self, x, y, w, h, color, radius=0):
        self.parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}" rx="{radius}"/>')

    def text(self, x, y, label, size=18, color=MUTED, align="start", bold=False):
        weight = 700 if bold else 400
        self.parts.append(f'<text x="{x}" y="{y}" text-anchor="{align}" font-family="DejaVu Sans,Arial,sans-serif" font-size="{size}" font-weight="{weight}" fill="{color}">{escape(str(label))}</text>')

    def save(self, name):
        OUT.mkdir(exist_ok=True, parents=True)
        (OUT / name).write_text("\n".join(self.parts + ["</svg>"])+"\n",
                                encoding="utf-8", newline="\n")


def outcomes(rows):
    c = Chart("Resultados por arquitectura", "1 000 000 de sorteos por perfil   /   Semilla 42   /   Cada barra representa el 100 %")
    for j, name in enumerate(["Éxito", "Ajuste", "Exceso"]):
        c.text(630+j*125, 147, name, 18, COLORS[j], "middle", True)
    for i, row in enumerate(rows):
        y = 199+i*66
        c.text(54, y, NAMES[i], 18, INK, bold=True)
        x = 193
        for j, key in enumerate(["success", "adjust", "extra"]):
            value = row[key]/row["trials"]
            c.rect(x, y-20, 357*value, 23, COLORS[j])
            x += 357*value
            c.text(630+j*125, y, f"{100*value:.4f} %", 17, COLORS[j], "middle", True)
    c.save("resultados.svg")


def convergence(rows):
    c = Chart("Desviación respecto a la probabilidad configurada",
              "Frecuencia de éxito menos probabilidad inicial, en puntos porcentuales (pp).")
    sizes = [500, 2000, 10000, 100000, 1000000]
    c.text(54, 142, "Sorteos", 17, MUTED, bold=True)
    for j, n in enumerate(sizes):
        c.text(257+150*j, 142, f"{n:,}".replace(",", " "), 17, MUTED, "middle", True)
    for i, row in enumerate(rows):
        y = 189+61*i
        c.text(54, y+6, NAMES[i], 18, INK, bold=True)
        for j, n in enumerate(sizes):
            key = row["key"]
            r = row if n == sizes[-1] else sample(key, n, row["seed"])
            diff = (r["success"]/n - PROFILES[key][0])*100
            x = 257+150*j
            shade = min(1, abs(diff)/2)
            rgb = [round(239-210*shade), round(246-165*shade), round(252-80*shade)]
            c.rect(x-70, y-24, 140, 49, "#%02x%02x%02x" % tuple(rgb), 9)
            c.text(x, y+6, f"{diff:+.4f}", 18, "white" if shade>.58 else INK, "middle", True)
    c.text(54, 361, "Mayor intensidad = mayor desviación absoluta. El color se satura a partir de 2 pp.", 16)
    c.save("convergencia.svg")


def sensitivity():
    c = Chart("Presupuesto mensual del VPS", "85 % de tareas locales   /   Extremos del rango estimado en USD   /   Escala común")
    for tick in range(0, 71, 10):
        x = 208+8*tick
        c.rect(x, 157, 1, 191, "#DBE3ED")
        c.text(x, 144, tick, 16, MUTED, "middle")
    for i, tasks in enumerate([600, 3000, 10000]):
        lo, hi = costs("vps", tasks, 85)["mensual_usd"]
        y = 188+65*i
        c.text(52, y+6, f"{tasks:,} tareas".replace(",", " "), 17, INK, bold=True)
        c.rect(208+8*lo, y-8, 8*(hi-lo), 16, COLORS[1], 8)
        c.text(927, y+6, f"{lo}–{hi} USD", 18, COLORS[1], "end", True)
    c.save("costos.svg")


if __name__ == "__main__":
    data = validate()
    outcomes(data)
    convergence(data)
    sensitivity()
    print("OK | SHA-256, CSV, JSON y réplica Python | 3 SVG generados")
