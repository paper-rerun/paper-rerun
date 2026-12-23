#!/usr/bin/env bash
# Baixa do RCSB so os PDB que os dois CSV do Ssym citam
set -euo pipefail
BASE=/mnt/e/Ciencia/noturno/2024-dieckhaus-thermompnn
DEST=$BASE/data/ssym_pdbs
mkdir -p "$DEST"
codigos=$(tail -q -n +2 "$BASE"/repo-v1/data_all/testing/ssym-5fold_clean_dir.csv "$BASE"/repo-v1/data_all/testing/ssym-5fold_clean_inv.csv \
  | cut -d, -f3 | sed 's/.$//' | tr 'a-z' 'A-Z' | sort -u)
echo "$codigos" | wc -l
for c in $codigos; do
  [ -s "$DEST/$c.pdb" ] && continue
  nice -n 19 curl -sS --fail -o "$DEST/$c.pdb" "https://files.rcsb.org/download/$c.pdb" || echo "falhou $c"
done
ls "$DEST" | wc -l
cd "$DEST" && sha256sum *.pdb | sha256sum
