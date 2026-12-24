#!/bin/bash
# Runs the authors' own encoding scripts, unmodified, from the manuscript worktree.
# They write ../../data/<name>-2048-3-true.pkl, so the output lands in repo-m/data.
set -e
export PYTHONPATH=/mnt/e/Ciencia/noturno/2022-probst-drfp/repo-m/src
PY=/root/venv-drfp/bin/python
cd /mnt/e/Ciencia/noturno/2022-probst-drfp/repo-m/scripts/encoding
OUT=/mnt/e/Ciencia/noturno/2022-probst-drfp/out
/usr/bin/time -f "bh %e s" nice -n 19 $PY encode_buchwald_hartwig_reactions.py > $OUT/encode_bh.log 2>&1 &
BH=$!
/usr/bin/time -f "sm %e s" nice -n 19 $PY encode_suzuki_miyaura_reactions.py > $OUT/encode_sm.log 2>&1 &
SM=$!
wait $BH; echo "bh exit $?"
wait $SM; echo "sm exit $?"
ls -la ../../data/*-2048-3-true.pkl | wc -l
