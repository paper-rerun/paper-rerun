#!/bin/bash
set -e
cd /mnt/e/Ciencia/noturno/2025-cassol-alphadiv
nice -n 19 /root/venv-alphadiv/bin/python -I scripts/09_ulp.py
{
  echo ""
  echo "--- what the working venv actually holds"
  /root/venv-alphadiv/bin/python -m pip list --format=freeze 2>/dev/null || ls /root/venv-alphadiv/lib/python3.11/site-packages | grep -iE "dist-info" | sed 's/-py3.*//;s/\.dist-info//'
  echo ""
  echo "--- clone"
  cd repo && git count-objects -vH | grep size-pack
} >> results/ulp.txt
tail -30 results/ulp.txt
