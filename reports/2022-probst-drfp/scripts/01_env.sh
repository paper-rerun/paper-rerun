#!/bin/bash
# Paper-era stack: the manuscript tag's environment.yml asks for python 3.7 and xgboost 1.3.3.
# 3.7 is past end of life, so we use 3.9, which still has wheels for xgboost 1.3.3.
# drfp is not installed: the manuscript worktree goes on PYTHONPATH, so the fingerprint code is the paper-era one.
set -e
export PATH="/root/.local/bin:$PATH"
cd /mnt/e/Ciencia/noturno/2022-probst-drfp
uv venv --clear --python 3.9 /root/venv-drfp
export VIRTUAL_ENV=/root/venv-drfp
uv pip install -q "xgboost==1.3.3" "numpy<2" "pandas<2" "scikit-learn<1.4" openpyxl "rdkit-pypi==2021.9.4" tqdm click
export PYTHONPATH=/mnt/e/Ciencia/noturno/2022-probst-drfp/repo-m/src
/root/venv-drfp/bin/python - <<'PY'
import xgboost, numpy, sklearn, pandas, rdkit, drfp, sys
print("python", sys.version.split()[0])
for m in (xgboost, numpy, sklearn, pandas, rdkit):
    print(m.__name__, getattr(m, "__version__", "?"))
print("drfp from", drfp.__file__)
PY
