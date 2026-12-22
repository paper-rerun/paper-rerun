#!/bin/bash
# Smoke test: one sequence through HaploCart and HaploGrep2 before the full run
set -eu
BASE=/mnt/e/Ciencia/noturno/2023-rubin-haplocart
OUT=$BASE/out
mkdir -p "$OUT" /root/hg
cd /root/hg
if [ ! -f haplogrep.jar ]; then
	unzip -o -q /root/haplogrep.zip
	ls
fi
# One sample out of the 311, just to see both tools answer
awk '/^>/{n++} n==1' "$BASE/inputs/empirical_311.fa" > /tmp/uma.fa
grep -c '^>' /tmp/uma.fa
time nice -n 19 "$HOME/vgan/bin/vgan-2.0.2" haplocart --hc-files "$HOME/share/vgan/hcfiles/" -f /tmp/uma.fa -t 8 -np -o /tmp/uma.hc.txt
cat /tmp/uma.hc.txt
nice -n 19 java -jar haplogrep.jar classify --in /tmp/uma.fa --format fasta --out /tmp/uma.hg.txt --phylotree 17
cat /tmp/uma.hg.txt
