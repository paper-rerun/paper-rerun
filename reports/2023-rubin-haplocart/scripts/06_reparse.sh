#!/bin/bash
# Finds the PDF page that holds the 2.6 table and re-extracts it with a wide layout,
# because the default extraction shifted the HaploGrep2 column by one row
cd /mnt/e/Ciencia/noturno/2023-rubin-haplocart
pdfinfo paper/s1.pdf | grep -i '^Pages'
P1=""
for p in $(seq 1 120); do
	if pdftotext -f $p -l $p -layout paper/s1.pdf - 2>/dev/null | grep -q AF381986; then
		P1=$p
		break
	fi
done
echo "pagina com AF381986: $P1"
pdftotext -f $((P1-2)) -l $((P1+6)) -layout paper/s1.pdf out/tab26_wide.txt
grep -n -B2 -A3 AF381986 out/tab26_wide.txt
