#!/bin/bash
set -e
OUT=/mnt/e/Ciencia/noturno/2025-cassol-alphadiv/results/ulp.txt
{
  echo ""
  echo "--- what the working venv actually holds"
  ls /root/venv-alphadiv/lib/python3.11/site-packages | grep "dist-info" | sed 's/\.dist-info//'
  echo ""
  echo "--- clone"
  cd /mnt/e/Ciencia/noturno/2025-cassol-alphadiv/repo && git count-objects -vH | grep size-pack
} >> "$OUT"
tail -20 "$OUT"
