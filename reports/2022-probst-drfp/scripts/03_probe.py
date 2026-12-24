# One fit, only to measure how long the authors' settings take on this machine.
# Uses their own load_data and their own XGBRegressor settings, nothing changed.
import sys, time, pickle
import numpy as np
sys.path.insert(0, "/mnt/e/Ciencia/noturno/2022-probst-drfp/repo-m/scripts/training")
from yield_prediction import load_data
from xgboost import XGBRegressor
from sklearn.metrics import r2_score

path = "/mnt/e/Ciencia/noturno/2022-probst-drfp/repo-m/data/FullCV_01-2048-3-true.pkl"
t0 = time.time()
X_train, y_train, X_valid, y_valid, X_test, y_test = load_data(path, split=2766)
print("shapes", X_train.shape, X_valid.shape, X_test.shape, flush=True)
model = XGBRegressor(n_estimators=999999, learning_rate=0.01, max_depth=12,
                     min_child_weight=6, colsample_bytree=0.6, subsample=0.8, random_state=42)
model.fit(X_train, y_train, eval_set=[(X_valid, y_valid)], early_stopping_rounds=20, verbose=False)
y_pred = model.predict(X_test, ntree_limit=model.best_ntree_limit)
print("best_iteration", model.best_iteration, "best_ntree_limit", model.best_ntree_limit)
print("r2", r2_score(y_test, y_pred))
print("seconds", round(time.time() - t0, 1))
