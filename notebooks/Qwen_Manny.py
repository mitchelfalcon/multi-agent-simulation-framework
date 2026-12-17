MODO = "demo"  # "qwen" para inferencia
RUTA = ""       # carpeta Transformers o PEFT, o archivo .gguf
BASE = ""       # solo para LoRA
from pathlib import Path
import csv, hashlib, json, os, platform, sys, time, traceback, zipfile
from datetime import datetime, timezone
from importlib.metadata import version, PackageNotFoundError
from io import StringIO
os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"
root = Path("/kaggle/input") if Path("/kaggle/input").exists() else Path("modelos")
out = Path("/kaggle/working") if Path("/kaggle/working").exists() else Path("evidencias_ollama")
out.mkdir(exist_ok=True)
candidates = set()
if root.is_dir():
    for f in root.rglob("*"):
        if f.is_file() and f.name in {"config.json","adapter_config.json"}:
            candidates.add(f.parent)
        if f.is_file() and f.suffix.lower()==".gguf":
            candidates.add(f)
        if f.suffix==".whl":
            print("Wheel disponible:", f)
print("Python",platform.python_version(),"| Modo",MODO)
for f in sorted(candidates): print("Candidato:",f)
packages = {}
for lib in ["transformers","torch","peft","llama-cpp-python"]:
    try: packages[lib]=version(lib)
    except PackageNotFoundError: packages[lib]="ausente"
print(packages)

PROFILES = {"local": (0.82, 0.13), "vps": (0.91, 0.06), "cloud": (0.95, 0.03)}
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



rows = [sample(k,1000000,42) for k in PROFILES]
for row, expected in zip(rows,[(819945,130384,49671),(910230,59854,29916),(950329,29868,19803)]):
    observed=tuple(row[k] for k in ("success","adjust","extra"))
    print(row["key"],observed, "OK" if observed==expected else "DIFERENCIA")
    if observed != expected: raise ValueError("Revisar la réplica de Monte Carlo")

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

def load_local(path,report):
    if path.suffix.lower()==".gguf":
        from llama_cpp import Llama
        llm=Llama(model_path=str(path),n_ctx=1024,n_threads=2,seed=42,verbose=False)
        def generate(messages):
            result=llm.create_chat_completion(messages=messages, temperature=0,max_tokens=48)
            return result["choices"][0]["message"]["content"]
        return generate
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    adapter=(path/"adapter_config.json").exists()
    if adapter and not BASE: raise ValueError("LoRA requiere la ruta BASE exacta")
    base=Path(BASE).expanduser() if adapter else path
    if not base.is_dir(): raise FileNotFoundError("No se encontró la carpeta base")
    gpu=torch.cuda.is_available()
    report["dispositivo"]=torch.cuda.get_device_name(0) if gpu else "CPU"
    report["base"]=base.name
    device="cuda" if gpu else "cpu"
    torch.manual_seed(42)
    tok=AutoTokenizer.from_pretrained(str(base),local_files_only=True,trust_remote_code=False)
    model=AutoModelForCausalLM.from_pretrained(str(base),local_files_only=True,
        torch_dtype=torch.float16 if gpu else torch.float32,trust_remote_code=False,
        use_safetensors=True)
    if adapter:
        from peft import PeftModel
        if not (path/"adapter_model.safetensors").is_file(): raise ValueError("Faltan pesos seguros del adaptador")
        model=PeftModel.from_pretrained(model,str(path),local_files_only=True)
    model=model.to(device).eval()
    def generate(messages):
        text=tok.apply_chat_template(messages, tokenize=False,add_generation_prompt=True,enable_thinking=False)
        inputs=tok(text,return_tensors="pt",add_special_tokens=False).to(device)
        with torch.inference_mode():
            output=model.generate(**inputs,max_new_tokens=48,do_sample=False)
        return tok.decode(output[0,inputs["input_ids"].shape[1]:],skip_special_tokens=True)
    return generate

stamp=datetime.now(timezone.utc)
report=dict(modo=MODO,utc=stamp.isoformat(),python=platform.python_version(),paquetes=packages,
            casos=[],total=4 if MODO=="demo" else 3)
try:
    if MODO=="demo": simulate_errors(report)
    elif MODO=="qwen":
        if not RUTA and len(candidates)!=1: raise ValueError("Especifica RUTA y adjunta los pesos de Qwen")
        path=Path(RUTA).expanduser() if RUTA else next(iter(candidates))
        if not path.exists(): raise FileNotFoundError("RUTA no existe")
        report["modelo"]=path.name
        start=time.perf_counter()
        generate=load_local(path,report)
        report["carga_s"]=round(time.perf_counter()-start,3)
        for key,prompt,expected in CASES:
            report["etapa"]=key
            start=time.perf_counter()
            raw=generate([{"role":"system","content":SYSTEM},{"role":"user","content":prompt}])
            report["casos"].append(dict(id=key,entrada=prompt,esperado=expected,obtenido=raw,
                estado=evaluate(raw,expected),tiempo_ms=round((time.perf_counter()-start)*1000,1)))
    else: raise ValueError("MODO debe ser demo o qwen")
except Exception as exc:
    report["error"]=type(exc).__name__+" | "+str(exc)
    traceback.print_exc()
report["correctos"]=sum(c["estado"]=="OK" for c in report["casos"])
report["salida"]=2 if "error" in report else int(report["correctos"]!=report["total"])
for case in report["casos"]:print(case)
buf=StringIO()
writer=csv.DictWriter(buf,fieldnames=list(rows[0]))
writer.writeheader()
writer.writerows(rows)
files={"informe.json":json.dumps(report,indent=2,ensure_ascii=False).encode(),"montecarlo.csv":buf.getvalue().encode()}
files["SHA256.txt"]="".join(hashlib.sha256(v).hexdigest()+"  "+k+chr(10) for k,v in files.items()).encode()
dest=out/("ALRO_"+stamp.strftime("%Y%m%dT%H%M%S%fZ")+".zip")
with zipfile.ZipFile(dest,"w",zipfile.ZIP_DEFLATED) as z:
    for name,data in files.items():z.writestr(name,data)
dest.with_suffix(".json").write_bytes(files["informe.json"])
print("Correctos",report["correctos"],"/",report["total"],"| Evidencia",dest)
if report["salida"]: raise RuntimeError(report.get("error","Clasificaciones incorrectas. Revisa informe.json"))
