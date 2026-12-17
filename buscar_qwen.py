"""Inventario local de nombres, sin abrir pesos, instalar paquetes ni enviar datos."""
import os
import sys
from pathlib import Path

home = Path.home()
roots = [Path(p).expanduser() for p in sys.argv[1:]] or [
    home / d for d in ("Downloads", "Desktop", "Documents", "source/repos",
                       ".cache/huggingface/hub", ".cache/kagglehub", ".ollama/models/manifests",
                       "OneDrive/Documents")
]
for base in roots:
    if not base.is_dir():
        continue
    print("Buscando en", base)
    for folder, dirs, files in os.walk(base):
        dirs[:] = [d for d in dirs if d not in {".git","node_modules","__pycache__"}
                   and not d.startswith(".venv") and not os.path.islink(os.path.join(folder,d))]
        for file in files:
            path = Path(folder) / file
            if (file.lower().endswith((".gguf",".whl",".safetensors","adapter_config.json"))
                or ("qwen" in str(path).lower() and (file in {"config.json","tokenizer.json"} or path.suffix in {"",".zip",".ipynb",".bin"}))):
                print(path)
