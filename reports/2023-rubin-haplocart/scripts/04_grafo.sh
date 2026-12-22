#!/bin/bash
# C6: node, edge and path counts of the HaploCart graph, straight from graph.xg with vg stats
set -eu
BASE=/mnt/e/Ciencia/noturno/2023-rubin-haplocart
mkdir -p "$BASE/out" "$HOME/vgan/bin"
cd "$HOME/vgan/bin"
if [ ! -x vg ]; then
	nice -n 19 curl -sSL -o vg https://github.com/vgteam/vg/releases/download/v1.44.0/vg
	chmod +x vg
fi
./vg version | head -2
echo "=== vg stats -z (nos e arestas)"
nice -n 19 ./vg stats -z "$HOME/share/vgan/hcfiles/graph.xg" | tee "$BASE/out/grafo_stats.txt"
echo "=== numero de paths"
nice -n 19 ./vg paths -L -x "$HOME/share/vgan/hcfiles/graph.xg" | wc -l | tee -a "$BASE/out/grafo_stats.txt"
echo "=== componentes conexos"
nice -n 19 ./vg stats -C "$HOME/share/vgan/hcfiles/graph.xg" | wc -l | tee -a "$BASE/out/grafo_stats.txt"
