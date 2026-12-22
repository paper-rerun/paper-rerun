#!/bin/bash
# Full run: both tools on the 311 empirical consensus and on the 25 of Table A
set -eu
BASE=/mnt/e/Ciencia/noturno/2023-rubin-haplocart
OUT=$BASE/out
HC=$HOME/vgan/bin/vgan-2.0.2
mkdir -p "$OUT"
cd /root/hg

for set in empirical_311 tabelaA_25
do
	echo "=== $set haplocart"
	/usr/bin/time -v nice -n 19 "$HC" haplocart --hc-files "$HOME/share/vgan/hcfiles/" \
		-f "$BASE/inputs/$set.fa" -t 16 -np -o "$OUT/$set.haplocart.tsv" \
		2> "$OUT/$set.haplocart.log" || echo "haplocart falhou em $set"
	echo "=== $set haplogrep2"
	nice -n 19 java -jar haplogrep.jar classify --in "$BASE/inputs/$set.fa" --format fasta \
		--out "$OUT/$set.haplogrep2.txt" --phylotree 17 > "$OUT/$set.haplogrep2.log" 2>&1 \
		|| echo "haplogrep falhou em $set"
done
wc -l "$OUT"/*.tsv "$OUT"/*.txt
