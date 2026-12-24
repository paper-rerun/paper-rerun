#!/bin/bash
# Runs the authors' training code at the manuscript tag. Scope cut on 23/12: Table 2 only,
# no Suzuki-Miyaura, so this calls 04b_treina_bh.py instead of yield_prediction.py's main().
# The timing probe sat 30+ min on one fit because xgboost opened 72 threads on 24 cores and
# fought itself. OMP_NUM_THREADS=24 fixes that; nice keeps the box usable meanwhile.
set -e
export PYTHONPATH=/mnt/e/Ciencia/noturno/2022-probst-drfp/repo-m/src
export OMP_NUM_THREADS=24
PY=/root/venv-drfp/bin/python
OUT=/mnt/e/Ciencia/noturno/2022-probst-drfp/out
cd /mnt/e/Ciencia/noturno/2022-probst-drfp/repo-m/scripts/training
/usr/bin/time -f "total %e s" nice -n 19 $PY -u /mnt/e/Ciencia/noturno/2022-probst-drfp/scripts/04b_treina_bh.py 2>&1 | tee $OUT/treino_manuscript.log
