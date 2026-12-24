# Escopo cortado em 23/12/2026, depois de congelar as claims

As claims ficaram congeladas em 23/12 19:35 (sha256 5a85c9dc...) e nao foram tocadas.
O que mudou foi so o que decidimos medir, e por que:

Um fit sozinho na linha mais pesada da Tabela 2 (Rand 70/30, 2490 linhas de treino) passou
de 30 minutos usando 22 nucleos e ainda nao tinha convergido. Sao 96 fits no total nas tres
funcoes do script dos autores, o que dava perto de 30 horas de relogio nesta maquina.

Decisao do Filipe: cortar escopo. Fica a Tabela 2 inteira (C1 a C13, Buchwald-Hartwig) e sai
a Tabela 3 (C14, Suzuki-Miyaura, 10 fits sobre 4032 linhas de treino cada, 3629 depois do
recorte de 10% que vira validacao).

O corte nao mexe no codigo dos autores. scripts/04b_treina_bh.py importa yield_prediction.py
e chama as mesmas duas funcoes que main() chamaria, na mesma ordem, sem editar nada.
Os 10 arquivos random_split_*-2048-3-true.pkl do Suzuki ja estao codificados e ficam no disco,
entao rodar C14 depois e so chamar yp.predict_suzuki_miyaura().

P1 (os hiperparametros do Methods, max_depth=15 etc) exige uma segunda rodada na linha
Rand 70/30 e nos quatro Test. Fica para depois que a rodada principal terminar e der tempo
medido de verdade, em vez de estimativa.

## Depois, com tempo medido (24/12/2026)

A rodada da Tabela 2 inteira levou 15178,78 s, ou seja 4 h 13 min, para os 86 fits
(7 fracoes x 10 arquivos FullCV, mais 4 Test x 4 seeds). A estimativa de ~30 h estava
errada por um fator de 6.

O erro foi meu, e a causa esta no probe: 03_probe.py rodou sem OMP_NUM_THREADS, entao o
xgboost abriu 72 threads em 24 nucleos (ps: pcpu 2312, 72 threads) e passou 30 min no mesmo
fit sem convergir, de tanto disputar nucleo consigo mesmo. A rodada de verdade fixou
OMP_NUM_THREADS=24 e o mesmo fit sai em poucos minutos. Nao e problema do artigo nem do
codigo dos autores; e configuracao de thread desta maquina.

Com 0,1234 s por linha de treino medido nessa rodada, a Tabela 3 (Suzuki-Miyaura, 10 fits
sobre 4032 linhas antes do recorte, que e a base em que a taxa foi medida) sai por volta de
1 h 23 min, nao as 30 h que motivaram o corte.
Os 10 arquivos random_split_*-2048-3-true.pkl continuam no disco.

## Escopo reaberto (24/12/2026)

Com o tempo real na mao, o Filipe mandou medir a Tabela 3. scripts/07_suzuki.sh rodou
yp.predict_suzuki_miyaura() no mesmo ambiente: 10 fits, 3122,85 s de relogio, 52 min.
C14 deu 0,854827 contra 0,85 +- 0,01 impresso: reproduz, e dentro da banda.

A estimativa daqui de cima, 1 h 23 min, errou 1,6x para mais. A taxa de 0,1234 s por linha de
treino veio do Buchwald-Hartwig e nao atravessa para outro conjunto: o early stopping para em
outro numero de arvores. Fica o registro de que estimativa por linha de treino so vale dentro
do mesmo conjunto de dados.

So sobraram fora da Tabela 3 as duas linhas do USPTO, que seguem em fora_do_alvo.
