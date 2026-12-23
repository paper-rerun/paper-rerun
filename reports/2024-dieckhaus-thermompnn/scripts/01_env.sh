#!/usr/bin/env bash
# Monta o venv CPU do ThermoMPNN a partir do pyproject do main, fora do /mnt/e pra nao arrastar
set -euo pipefail
cd /mnt/e/Ciencia/noturno/2024-dieckhaus-thermompnn/repo
export UV_PROJECT_ENVIRONMENT=/root/venv-thermompnn
nice -n 19 /root/.local/bin/uv sync --extra cpu
"$UV_PROJECT_ENVIRONMENT/bin/python" - <<'PY'
import torch, pytorch_lightning as lightning, pandas, numpy, torchmetrics, omegaconf, sys
print("python", sys.version.split()[0])
for m in (torch, lightning, pandas, numpy, torchmetrics, omegaconf):
    print(m.__name__, getattr(m, "__version__", "?"))
print("cuda disponivel:", torch.cuda.is_available())
PY
