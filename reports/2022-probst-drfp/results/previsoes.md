# P1, P2 e P3 - resultado

Rodada `scripts/06_previsoes.py`, 52 fits, 15589,95 s de relogio. Log cru em `out/previsoes.log`.
As tres previsoes estavam escritas em `claims.json`, congelado em 23/12 as 19:35, antes de
qualquer fit.

## P3 - determinismo: confirmado

O braco `codigo` da rodada de previsoes repete exatamente o que `04b_treina_bh.py` ja tinha
feito. Os cinco valores batem ate o ultimo digito:

| linha | rodada principal | rodada de previsoes |
|---|---|---|
| Rand 70/30 | 0.9497840936549806 | 0.9497840936549806 |
| Test 1 | 0.8068988268838185 | 0.8068988268838185 |
| Test 2 | 0.8282009108093503 | 0.8282009108093503 |
| Test 3 | 0.711431626186257 | 0.711431626186257 |
| Test 4 | 0.49467786829580307 | 0.49467786829580307 |

Mesmo o desvio padrao bate. Uma ressalva: o braco `codigo` e um laco nosso em volta do
`load_data` deles, nao uma chamada a `predict_buchwald_hartwig_cv()`. Entao a igualdade testa duas
coisas de uma vez, determinismo e fidelidade do nosso laco. Como deu igual ate o ultimo digito, as
duas passam; se tivesse dado diferente, nao daria para saber qual delas falhou. `load_data` corta por indice fixo e semeia o sorteio da validacao
com 42, e o xgboost com `random_state` fixo e determinista em CPU. Entao os numeros da Tabela 2
nao dependem de sorte: quem rodar o mesmo codigo nos mesmos dados tira o mesmo R2.

## P1 - os hiperparametros do Methods nao sao os do codigo: confirmado

O Methods diz `max_depth=15, min_child_weight=8, colsample_bytree=0.2125, subsample=1`.
As duas arvores do repo usam `12, 6, 0.6, 0.8`. Rodamos os dois conjuntos nas mesmas cinco linhas:

| linha | impresso | codigo (12/6/0.6/0.8) | Methods (15/8/0.2125/1) |
|---|---|---|---|
| Rand 70/30 | 0.95 | 0.949784 | 0.950148 |
| Test 1 | 0.81 | 0.806899 | 0.811589 |
| Test 2 | 0.83 | 0.828201 | 0.774306 |
| Test 3 | 0.71 | 0.711432 | 0.688243 |
| Test 4 | 0.49 | 0.494678 | 0.524832 |

Somando a distancia ate o valor impresso, o codigo erra 0,0112 no total e o Methods erra 0,1140,
dez vezes mais. Pela regra de comparacao congelada, com os valores do Methods as linhas Test 2,
Test 3 e Test 4 cairiam em *nao reproduz* (0.77 contra 0.83, 0.69 contra 0.71, 0.52 contra 0.49).

Nas duas primeiras linhas o Methods chega mais perto, mas por margem que nao muda arredondamento:
0.950148 e 0.949784 arredondam os dois para 0.95, e 0.811589 e 0.806899 os dois para 0.81.

Ou seja: a tabela impressa foi gerada pelo codigo, nao pela descricao. Quem tentar reproduzir o
artigo a partir do Methods erra tres das cinco linhas que medimos com os valores do Methods. As
outras seis linhas Rand nao foram rodadas assim, entao o estrago pode ser maior. Vale a correcao.

## P2 - o corte de predicao negativa: confirmado, e o efeito e minusculo

O HEAD acrescentou `y_pred[y_pred < 0.0] = 0.0`, que o `manuscript` nao tem. Medimos os dois
sobre o mesmo fit, de graca:

| linha | cru | cortado | diferenca |
|---|---|---|---|
| Rand 70/30 | 0.949784 | 0.950082 | +0.000298 |
| Test 1 | 0.806899 | 0.806983 | +0.000084 |
| Test 2 | 0.828201 | 0.828203 | +0.000002 |
| Test 3 | 0.711432 | 0.711488 | +0.000056 |
| Test 4 | 0.494678 | 0.494685 | +0.000007 |

Sempre para cima, como previsto, e sempre pequeno demais para mudar um veredito. O modelo preve
yield negativo em 3,8% das reacoes de teste na linha 70/30 (451 de 11890) e entre 1,3% e 2,8%
nos quatro Test. Predicao negativa de rendimento nao existe no mundo, entao o corte do HEAD esta
certo; ele so nao e o que explica numero nenhum da tabela.
