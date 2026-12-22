#!/bin/bash
# Pega os arquivos de grafo do HaploCart no FTP publico do DTU, um por um
set -u
DEST="$HOME/share/vgan/hcfiles"
mkdir -p "$DEST"
cd "$DEST"
for f in children.txt graph.dist graph.gbwt graph.gg graph.giraffe.gbz graph.og graph.ry graph.snarls graph.xg graph_paths k17_w18.min k31_w11.min mappability.tsv parents.txt parsed_pangenome_mapping path_supports
do
	if [ -s "$f" ]; then
		echo "ja tem $f"
		continue
	fi
	nice -n 19 curl -sS --connect-timeout 30 -o "$f" "ftp://ftp.healthtech.dtu.dk/public/haplocart/hcfiles/$f" || echo "FALHOU $f"
done
ls -l
du -sh .
