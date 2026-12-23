| claim | onde | metrica | artigo | v1 seed1 | seed2 | seed3 | media v1 | arred. | veredito (media) | por passada | main |
|---|---|---|---|---|---|---|---|---|---|---|---|
| C1 | mega_test | RMSE | 0.71 | 0.717096 | 0.718365 | 0.717134 | 0.717532 | 0.72 | perto | igual nas tres | 0.717472 |
| C2 | mega_test | PCC | 0.75 | 0.753792 | 0.752623 | 0.753567 | 0.753327 | 0.75 | reproduz | igual nas tres | 0.753971 |
| C3 | mega_test | SCC | 0.73 | 0.721894 | 0.721159 | 0.722778 | 0.721944 | 0.72 | perto | igual nas tres | 0.722459 |
| C4 | fireprot_HF | RMSE | 1.55 | 1.505148 | 1.502839 | 1.503955 | 1.503981 | 1.5 | nao reproduz | igual nas tres | 1.501492 |
| C5 | fireprot_HF | PCC | 0.65 | 0.645442 | 0.647063 | 0.646798 | 0.646434 | 0.65 | reproduz | igual nas tres | 0.647112 |
| C6 | fireprot_HF | SCC | 0.66 | 0.647705 | 0.649952 | 0.648162 | 0.648606 | 0.65 | perto | igual nas tres | 0.649062 |
| C7 | ssym_dir | RMSE | 1.12 | 1.091477 | 1.086842 | 1.099890 | 1.092736 | 1.09 | nao reproduz | igual nas tres | 1.092386 |
| C8 | ssym_dir | PCC | 0.72 | 0.728854 | 0.732476 | 0.721649 | 0.727660 | 0.73 | perto | perto / perto / reproduz | 0.728014 |
| C9 | ssym_inv | RMSE | 1.53 | 1.506221 | 1.503847 | 1.509430 | 1.506499 | 1.51 | nao reproduz | igual nas tres | 1.503436 |
| C10 | ssym_inv | PCC | 0.60 | 0.599633 | 0.603141 | 0.597602 | 0.600125 | 0.6 | reproduz | igual nas tres | 0.602697 |
| C11 | ssym_dir | n mutacoes | 342 | 342 | 342 | 342 | 342 | 342 | reproduz | igual nas tres | 342 |
| C12 | mega_test (ProteinMPNN) | RMSE | 1.30 | 3.866848 | - | - | 3.866848 | 3.87 | nao reproduz | passada unica | - |

Controle de determinismo do main em ssym_dir: rmse 1.092386 vs 1.092386, pcc 0.728014 vs 0.728014 -> identicas

Espalhamento das tres passadas em v1.0.0 (augment_eps=0,05):
C1 mega_test rmse: min 0.717096 max 0.718365 amplitude 0.001269
C2 mega_test pcc: min 0.752623 max 0.753792 amplitude 0.001169
C3 mega_test scc: min 0.721159 max 0.722778 amplitude 0.001619
C4 fireprot_HF rmse: min 1.502839 max 1.505148 amplitude 0.002309
C5 fireprot_HF pcc: min 0.645442 max 0.647063 amplitude 0.001621
C6 fireprot_HF scc: min 0.647705 max 0.649952 amplitude 0.002247
C7 ssym_dir rmse: min 1.086842 max 1.099890 amplitude 0.013048
C8 ssym_dir pcc: min 0.721649 max 0.732476 amplitude 0.010827
C9 ssym_inv rmse: min 1.503847 max 1.509430 amplitude 0.005583
C10 ssym_inv pcc: min 0.597602 max 0.603141 amplitude 0.005539
