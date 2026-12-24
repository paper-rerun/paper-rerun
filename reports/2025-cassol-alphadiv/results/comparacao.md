# Comparacao - Cassol, Ibanez e Bustamante, Sci Rep 15:622 (2025)

Claims congeladas em `claims.json` (sha256 `aada1552746e2b39fc02dacf723d096c6dd9de532d4e288c4211107bf1eb5256`,
2026-12-24T08:37:26-03:00) antes de qualquer calculo nosso.

Entradas, todas com sha256 em `checksums.txt`: `alpha_aggregated.tsv`, `alpha-aggregated-rare.tsv`,
`corr_lin.tsv` e `corr_lin_stats.tsv`, do repo deles no HEAD `d49462c5`. O texto do artigo esta em
`paper/fulltext.xml` (baixado do Europe PMC, CC BY) e em `paper/texto.txt`.

Codigo: `scripts/03_recount.py` refaz as celulas 18 e 19 do `figuras.ipynb` deles. Nao e o notebook rodado
como esta: e uma reimplementacao dessas duas celulas, e ela faz o ajuste duas vezes, por `folder` como a
celula commitada manda e tambem por `dataset`, que nao existe no notebook deles. Os 34 R2 que conferimos
saem desse segundo ajuste. Ambiente: quatro das seis versoes que o `requirements.txt` deles fixa (numpy
1.25.1, pandas 2.0.3, plotly 5.15.0, scipy 1.11.1) mais statsmodels 0.14.0. As outras duas, matplotlib
3.7.2 e seaborn 0.12.2, nao entraram: nenhuma toca o OLS das celulas 18 e 19. O conteudo do venv esta em
`results/ulp.txt`.

## O que bate

| Claim | Impresso | Nosso | Veredito |
|---|---|---|---|
| C2 projetos | 13 | 13 (depois de tirar as duas pastas `_dada_`) | reproduz |
| C3 metricas | 19 | as 19 existem como coluna na tabela | reproduz |
| C4 media do Gini | 0,99 | 0,991259, nas 5.120 linhas sem `_dada_` | reproduz |
| C5 desvio do Gini | 0,0083 | 0,008323513, nas mesmas 5.120 linhas | reproduz |
| C6-C39, os 34 R2 | ver `corr_lin.tsv` | iguais bit a bit | reproduz, 34 de 34 |
| C40-C47, as 8 estatisticas | ver `corr_lin_stats.tsv` | iguais | reproduz, 8 de 8 |

Os 68 p-valores da mesma tabela tambem batem, nas 5 casas em que ela os imprime.

As duas do Gini precisam do subconjunto dito, e e o mesmo que da os 13 projetos do C2. Na tabela inteira, de
5.217 linhas, o desvio e 0,008368857359317194, que arredonda pra 0,0084 e erraria o 0,0083 impresso por uma
unidade; tirando as duas pastas `_dada_` da 0,008323513, que arredonda pra 0,0083. A media da 0,99 nos dois
casos. Medimos cinco subconjuntos (`results/gini.txt`) e registramos como reproduz nesse subconjunto, nao na
tabela como ela vem.

Sobre os 34 R2: nao e so o digito impresso. A string decimal de cada linha do `corr_lin.tsv` e igual
caractere por caractere ao `repr()` do nosso float, nas 34 linhas, ou seja o mesmo float64. O
`results/recount.json` guarda os dois lados (`printed_r2_text` e `our_r2_repr`) pra isso poder ser
conferido sem passar por conversor nenhum. Vale notar que o conversor padrao do pandas erra ao reler o
arquivo em 6 dessas 34 linhas - 2 ULP em tres delas e 1 ULP nas outras tres, medido em
`results/ulp.txt`; o script le com `float_precision="round_trip"`.

## O que nao bate

**C1, as 4.596 amostras.** A tabela que alimenta as figuras tem 5.217 linhas. Rodamos quinze filtros e
nenhum chega a 4.596. Treze estao na tabela abaixo; os dois de fora sao redundantes (sem `_dada_`, sem
repetir dataset + `sample-id`, 5.054, e a rarefeita sem os `_dada_`, que e a propria rarefeita, 4.831):

| Filtro | Linhas |
|---|---|
| tabela inteira | 5.217 |
| sem as duas pastas `_dada_` | 5.120 |
| sem `_dada_`, sem repetir pasta + `sample-id` | 5.053 |
| sem `_dada_`, com `faith_pd` presente | 5.045 |
| sem `_dada_`, com as 19 metricas presentes | 5.045 |
| sem `_dada_`, faith presente e depois sem repetir | 4.978 |
| tabela rarefeita (`alpha-aggregated-rare.tsv`) | 4.831 |
| rarefeita, sem repetir pasta + `sample-id` | 4.768 |
| amostras nas duas tabelas | 4.766 |
| rarefeita, com `faith_pd` presente | 4.759 |
| rarefeita, faith presente e depois sem repetir | 4.696 |
| nas duas tabelas, com faith presente | 4.694 |
| rarefeita, com as 19 metricas presentes | 2.318 |
| **impresso no artigo** | **4.596** |

O mais perto e 4.694, que e 98 a mais. Nao tentamos adivinhar qual corte produz 4.596. O unico corte de
projeto que o artigo descreve e "Projects were excluded if they lacked associated metadata, but not if there
were missing samples reported in the metadata", e o unico de amostra e "Samples identified as paired-end
that only had a single read were removed" - que acontece antes da tabela agregada, entao nao da criterio
aplicavel nas linhas que foram publicadas.

## Dois problemas no codigo deles

**1. A celula que escreveu o `corr_lin.tsv` nao e a que esta commitada.** A celula 18 agrupa por
`color='folder'` e a 19 indexa o resultado com `diversities.folder.unique()`. Rodando isso sai um ajuste
por pasta: 15 grupos na tabela como ela esta. Mas o `corr_lin.tsv` tem 34 linhas, com nome no nivel de
`dataset`. Agrupando por `dataset` saem 38 grupos, e conferimos por conjunto que os 34 da tabela deles sao
exatamente esses 38 menos os 4 que vem das pastas `_dada_` (diferenca simetrica vazia). Ou seja, o notebook
commitado nao regenera o arquivo commitado: falta a troca de `folder` pra `dataset` e o descarte das
rodadas DADA2.

As duas pastas `_dada_` sao a checagem com DADA2 que o artigo descreve - "All datasets were also processed
with DADA2 to verify its impact on singleton values, but all further tests were performed only on the
DEBLUR results". De passagem: o artigo diz *all datasets*, e a tabela publicada traz essa segunda versao de
2 das 13 pastas.

**2. A lista `metrics` da celula 1 tem 18 das 19 metricas.** Falta `dominance`, que o artigo lista na
categoria Dominance e que existe como coluna. O efeito e estreito, e so onde essa lista e usada: a tabela
`describe()` da propria celula 1 e as tres celulas de figura que a consomem - 4 (AC03), 6 (AC04) e 29, que
os autores tambem rotulam AC04 mas que e outra figura, contra `shannon_entropy` no eixo X. A metrica
aparece nominalmente nas celulas 10 e 25, entao as figuras de dominancia a incluem.

Um terceiro, menor: o `requirements.txt` nao tem statsmodels, de que a linha de tendencia `ols` do plotly
depende. Montamos um ambiente com exatamente o que o arquivo pede e rodamos nele a mesma chamada da celula 18
(reimplementada, como acima): levanta
`ModuleNotFoundError: No module named 'statsmodels'` em `plotly/express/trendline_functions/__init__.py`
linha 43 (log em `results/clean_env.log`).

## Custo

Clone de 47,86 MiB (`size-pack`). Os 38 ajustes OLS levam 18,14 s de relogio. O gasto real foi montar os
dois ambientes, quase tudo baixando as versoes fixas; so o de checagem ficou registrado, em
`results/clean_env.log`: 9,93 s resolvendo, 1 min 21 s preparando e 21,26 s instalando os 17 pacotes. O do
ambiente de trabalho nao foi gravado, entao nao damos numero pra ele.
