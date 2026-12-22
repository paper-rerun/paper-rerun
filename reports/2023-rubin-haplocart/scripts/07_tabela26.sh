#!/bin/bash
# Extract the 2.6 table one page at a time. Extracting the whole PDF at once
# shifts the HaploGrep2 column by a row on the pages where a cell wraps
cd /mnt/e/Ciencia/noturno/2023-rubin-haplocart
rm -f out/tab26_paginas.txt
for p in $(seq 66 78); do
	pdftotext -f $p -l $p -layout paper/s1.pdf - >> out/tab26_paginas.txt
done
wc -l out/tab26_paginas.txt
