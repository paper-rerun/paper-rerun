#!/usr/bin/env bash
# Linha de base do ProteinMPNN (C12) e uma segunda passada no main so no ssym_dir,
# pra testar a previsao de que o main repete o mesmo numero e a tag nao
set -euo pipefail
PY=/root/venv-thermompnn/bin/python
D=/mnt/e/Ciencia/noturno/2024-dieckhaus-thermompnn/scripts
nice -n 19 "$PY" -I "$D/07_baseline.py" repo-v1 baseline_v1 2>&1 | tail -3
nice -n 19 "$PY" -I "$D/05_bench.py" --repo repo --tag main_seed2 --seed 2 --conjuntos ssym_dir 2>&1 | grep -E '^\[' || true
echo FIM
