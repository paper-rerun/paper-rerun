#!/bin/bash
# C7: count nodes and named haplogroups in the Phylotree 17 that HaploGrep2 ships
set -eu
BASE=/mnt/e/Ciencia/noturno/2023-rubin-haplocart
mkdir -p "$BASE/out"
cd /root/hg
unzip -o -q haplogrep.jar phylotree17.xml -d /root/hg/pt17 2>/dev/null || unzip -l haplogrep.jar | grep -i phylotree | head
ls -l /root/hg/pt17 2>/dev/null || true
cp -f /root/hg/pt17/phylotree17.xml "$BASE/out/phylotree17.xml" 2>/dev/null || true
