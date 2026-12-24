#!/bin/bash
set -e
cd /mnt/e/Ciencia/noturno/2025-cassol-alphadiv
nice -n 19 /root/venv-alphadiv/bin/python -I scripts/03_recount.py
