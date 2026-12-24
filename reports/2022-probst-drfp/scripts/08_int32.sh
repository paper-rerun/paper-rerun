#!/bin/bash
cd /mnt/e/Ciencia/noturno/2022-probst-drfp/repo-m
PYTHONPATH=/mnt/e/Ciencia/noturno/2022-probst-drfp/repo-m/src \
  nice -n 19 /root/venv-drfp/bin/python -I /mnt/e/Ciencia/noturno/2022-probst-drfp/scripts/08_int32.py
