#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
if [[ ! -x .venv-wsl/bin/python ]]; then
  python3 -m venv --without-pip .venv-wsl
fi
.venv-wsl/bin/python -m unittest discover -s tests -v
exec .venv-wsl/bin/python simulador.py --serve --port "${1:-8000}"
