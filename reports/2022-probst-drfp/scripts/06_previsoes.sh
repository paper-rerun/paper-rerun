#!/bin/bash
set -e
# No PYTHONPATH here: python -I implies -E, and the script puts the authors' training
# folder on sys.path itself. It reads their pickles and never imports drfp.
export OMP_NUM_THREADS=24
OUT=/mnt/e/Ciencia/noturno/2022-probst-drfp/out
/usr/bin/time -f "total %e s" nice -n 19 /root/venv-drfp/bin/python -I -u \
  /mnt/e/Ciencia/noturno/2022-probst-drfp/scripts/06_previsoes.py 2>&1 | tee $OUT/previsoes.log
