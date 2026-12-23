#!/usr/bin/env bash
# Tres passadas na tag do artigo (ruido de 0,05 A ligado) e uma no main (ruido desligado)
set -euo pipefail
PY=/root/venv-thermompnn/bin/python
S=/mnt/e/Ciencia/noturno/2024-dieckhaus-thermompnn/scripts/05_bench.py
for s in 1 2 3; do
  nice -n 19 "$PY" -I "$S" --repo repo-v1 --tag "v1_seed$s" --seed "$s" 2>&1 | grep -E '^\[' || true
done
nice -n 19 "$PY" -I "$S" --repo repo --tag main --seed 1 2>&1 | grep -E '^\[' || true
echo FIM
