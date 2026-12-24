#!/bin/bash
# Same environment as 04_treina.sh. 10 fits at split 4032, one per random_split.
set -e
export PYTHONPATH=/mnt/e/Ciencia/noturno/2022-probst-drfp/repo-m/src
export OMP_NUM_THREADS=24
PY=/root/venv-drfp/bin/python
OUT=/mnt/e/Ciencia/noturno/2022-probst-drfp/out
cd /mnt/e/Ciencia/noturno/2022-probst-drfp/repo-m/scripts/training
/usr/bin/time -f "total %e s" nice -n 19 $PY -u /mnt/e/Ciencia/noturno/2022-probst-drfp/scripts/07_suzuki.py 2>&1 | tee $OUT/suzuki.log
