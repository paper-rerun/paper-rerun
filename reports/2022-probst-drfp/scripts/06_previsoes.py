# Tests the three predictions frozen in claims.json, on the two rows that matter:
# Rand 70/30 (the biggest split, 10 files) and the four out-of-sample tests.
#
# P1 - the Methods text lists max_depth=15, min_child_weight=8, colsample_bytree=0.2125,
#      subsample=1. The code uses 12, 6, 0.6, 0.8. We fit both and see which one lands on
#      the printed table.
# P2 - HEAD adds y_pred[y_pred < 0.0] = 0.0, the manuscript tag does not. Clipping is a
#      post-processing step, so we get both numbers out of the same fit, for free.
# P3 - determinism. The code arm here repeats what 04b already ran, so an identical pass
#      has to give an identical R2. That is the check, not extra work.
import sys
from statistics import stdev
import numpy as np
from sklearn.metrics import r2_score
from xgboost import XGBRegressor

sys.path.insert(0, "/mnt/e/Ciencia/noturno/2022-probst-drfp/repo-m/scripts/training")
import yield_prediction as yp

DATA = "/mnt/e/Ciencia/noturno/2022-probst-drfp/repo-m/data"

CODIGO = dict(max_depth=12, min_child_weight=6, colsample_bytree=0.6, subsample=0.8)
METHODS = dict(max_depth=15, min_child_weight=8, colsample_bytree=0.2125, subsample=1)


def um_fit(caminho, split, seed, params):
    X_train, y_train, X_valid, y_valid, X_test, y_test = yp.load_data(caminho, split=split)
    model = XGBRegressor(n_estimators=999999, learning_rate=0.01, random_state=seed, **params)
    model.fit(X_train, y_train, eval_set=[(X_valid, y_valid)],
              early_stopping_rounds=20, verbose=False)
    y_pred = model.predict(X_test, ntree_limit=model.best_ntree_limit)
    cru = r2_score(y_test, y_pred)
    cortado = y_pred.copy()
    cortado[cortado < 0.0] = 0.0
    return cru, r2_score(y_test, cortado), int((y_pred < 0.0).sum()), len(y_pred)


def roda(nome, params):
    # Rand 70/30, the same ten files and the same split the table uses
    crus, cortados, negativos, total = [], [], 0, 0
    for i in range(1, 11):
        c, k, n, t = um_fit(f"{DATA}/FullCV_{str(i).zfill(2)}-2048-3-true.pkl", 2766, 42, params)
        crus.append(c); cortados.append(k); negativos += n; total += t
        print(f"{nome} 70/30 file {i} {c!r} {k!r} neg {n}/{t}", flush=True)
    print(f"{nome} 70/30 cru {sum(crus)/len(crus)} {stdev(crus)}", flush=True)
    print(f"{nome} 70/30 cortado {sum(cortados)/len(cortados)} {stdev(cortados)}", flush=True)
    print(f"{nome} 70/30 negativos {negativos}/{total}", flush=True)

    for i in range(1, 5):
        crus, cortados, negativos, total = [], [], 0, 0
        for seed in [42, 69, 2222, 2626]:
            c, k, n, t = um_fit(f"{DATA}/Test{i}-2048-3-true.pkl", 3058, seed, params)
            crus.append(c); cortados.append(k); negativos += n; total += t
        print(f"{nome} Test {i} cru {sum(crus)/len(crus)} {stdev(crus)}", flush=True)
        print(f"{nome} Test {i} cortado {sum(cortados)/len(cortados)} {stdev(cortados)}", flush=True)
        print(f"{nome} Test {i} negativos {negativos}/{total}", flush=True)


roda("codigo", CODIGO)
roda("methods", METHODS)
