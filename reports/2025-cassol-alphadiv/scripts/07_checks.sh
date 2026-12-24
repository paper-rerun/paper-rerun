#!/bin/bash
set -e
cd /mnt/e/Ciencia/noturno/2025-cassol-alphadiv
nice -n 19 /root/venv-alphadiv/bin/python -I scripts/07_checks.py
echo "--- clone size"
cd repo && git count-objects -vH | grep size-pack
