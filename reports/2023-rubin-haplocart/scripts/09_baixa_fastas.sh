#!/bin/bash
# Registra como os FASTA foram baixados, pra qualquer um refazer e conferir o checksum.
# Sem e-mail no parametro: o NCBI aceita so o tool, e e-mail do Filipe nao sai daqui.
set -e
cd "$(dirname "$0")/.."
EFETCH="https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
baixa() {
	ids=$(tr '\n' ',' < "$1" | sed 's/,$//')
	nice -n 19 curl -s -A "paper-rerun/1.0" \
		--data-urlencode "db=nuccore" \
		--data-urlencode "id=$ids" \
		--data-urlencode "rettype=fasta" \
		--data-urlencode "retmode=text" \
		--data-urlencode "tool=paper-rerun" \
		"$EFETCH" -o "$2"
	grep -c '^>' "$2"
}
baixa inputs/accessions_311.txt inputs/empirical_311.fa
baixa inputs/accessions_tabelaA_25.txt inputs/tabelaA_25.fa
sha256sum inputs/empirical_311.fa inputs/tabelaA_25.fa
