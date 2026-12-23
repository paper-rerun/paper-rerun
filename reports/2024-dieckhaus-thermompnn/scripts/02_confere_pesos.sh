#!/usr/bin/env bash
# Abre os .pt so com weights_only=True: se passar, sao tensores, sem pickle executavel
set -euo pipefail
cd /mnt/e/Ciencia/noturno/2024-dieckhaus-thermompnn
/root/venv-thermompnn/bin/python -I - <<'PY'
import torch, hashlib, glob, os
for p in sorted(glob.glob("repo/models/*.pt") + glob.glob("repo/vanilla_model_weights/*.pt")):
    h = hashlib.sha256(open(p,"rb").read()).hexdigest()
    try:
        d = torch.load(p, map_location="cpu", weights_only=True)
        keys = list(d.keys())[:4] if hasattr(d,"keys") else type(d).__name__
        print("OK   ", os.path.basename(p), h[:16], keys)
    except Exception as e:
        print("FALHA", os.path.basename(p), h[:16], type(e).__name__, str(e)[:200])
PY
