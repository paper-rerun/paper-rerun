# Linha de base ProteinMPNN no Megascale (claim C12), com a classe dos proprios autores
import io, json, os, sys, time
import torch
from omegaconf import OmegaConf
from torchmetrics import MeanSquaredError, SpearmanCorrCoef, PearsonCorrCoef

BASE = "/mnt/e/Ciencia/noturno/2024-dieckhaus-thermompnn"
REPO = os.path.join(BASE, sys.argv[1] if len(sys.argv) > 1 else "repo-v1")
TAG = sys.argv[2] if len(sys.argv) > 2 else "baseline_v1"
sys.path.insert(0, REPO); sys.path.insert(0, os.path.join(REPO, "analysis"))
os.chdir(REPO)

from datasets import MegaScaleDataset  # noqa: E402
sys.path.insert(0, os.path.join(REPO, "analysis"))
from thermompnn_benchmarking import ProteinMPNNBaseline  # noqa: E402

cfg = OmegaConf.create({
    "platform": {"accel": "cpu", "cache_dir": os.path.join(BASE, "out", "cache_" + TAG), "thermompnn_dir": REPO},
    "data_loc": {
        "megascale_csv": os.path.join(REPO, "data_all/testing/mega_test.csv"),
        "megascale_splits": os.path.join(BASE, "out/mega_splits_nosso.pkl"),
        "megascale_pdbs": os.path.join(BASE, "data/megascale_pdbs/AlphaFold_model_PDBs"),
    },
    "model": {"hidden_dims": [64, 32], "subtract_mut": True, "num_final_layers": 2,
              "freeze_weights": True, "load_pretrained": True, "lightattn": True},
})
os.makedirs(cfg.platform.cache_dir, exist_ok=True)
torch.manual_seed(1); torch.set_num_threads(16)

modelo = ProteinMPNNBaseline(cfg, version="v_48_020.pt").eval()
eps = float(modelo.prot_mpnn.features.augment_eps)
ds = MegaScaleDataset(cfg, "test")
rmse, pcc, scc = MeanSquaredError(squared=False), PearsonCorrCoef(), SpearmanCorrCoef()
t0 = time.time(); n = 0
with torch.no_grad():
    for pdb, mutacoes in ds:
        pred, _ = modelo(pdb, mutacoes)
        for mut, saida in zip(mutacoes, pred):
            if mut.ddG is None or saida is None:
                continue
            rmse.update(saida["ddG"].reshape(-1), mut.ddG.reshape(-1))
            pcc.update(saida["ddG"].reshape(-1), mut.ddG.reshape(-1))
            scc.update(saida["ddG"].reshape(-1), mut.ddG.reshape(-1))
            n += 1
m = {"tag": TAG, "repo": os.path.basename(REPO), "augment_eps": eps, "n": n,
     "rmse": round(float(rmse.compute()), 6), "pcc": round(float(pcc.compute()), 6),
     "scc": round(float(scc.compute()), 6), "segundos": round(time.time() - t0, 1)}
print(m, flush=True)
io.open(os.path.join(BASE, "out", f"metricas_{TAG}.json"), "w", encoding="utf-8", newline="\n").write(
    json.dumps(m, indent=2) + "\n")
