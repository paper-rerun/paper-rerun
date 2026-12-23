# Roda o checkpoint publicado do ThermoMPNN nos quatro conjuntos de teste, em CPU.
# As classes de dado e o modelo sao os dos autores, importados do repo; o laco e nosso,
# porque o deles e preso a cuda. Metricas pela mesma torchmetrics, no mesmo pool.
import argparse, io, json, os, sys, time
import torch
from omegaconf import OmegaConf
from torchmetrics import MeanSquaredError, SpearmanCorrCoef, PearsonCorrCoef

BASE = "/mnt/e/Ciencia/noturno/2024-dieckhaus-thermompnn"

ap = argparse.ArgumentParser()
ap.add_argument("--repo", required=True, help="repo-v1 (tag do artigo) ou repo (main)")
ap.add_argument("--tag", required=True, help="nome da corrida, vira nome de arquivo")
ap.add_argument("--seed", type=int, default=None)
ap.add_argument("--conjuntos", default="mega_test,fireprot_HF,ssym_dir,ssym_inv")
args = ap.parse_args()

REPO = os.path.join(BASE, args.repo)
sys.path.insert(0, REPO)
os.chdir(REPO)

from datasets import MegaScaleDataset, FireProtDataset, ddgBenchDataset  # noqa: E402
from train_thermompnn import TransferModelPL  # noqa: E402

cfg = OmegaConf.create({
    "platform": {"accel": "cpu", "cache_dir": os.path.join(BASE, "out", "cache_" + args.tag),
                 "thermompnn_dir": REPO},
    "data_loc": {
        "megascale_csv": os.path.join(REPO, "data_all/testing/mega_test.csv"),
        "megascale_splits": os.path.join(BASE, "out/mega_splits_nosso.pkl"),
        "megascale_pdbs": os.path.join(BASE, "data/megascale_pdbs/AlphaFold_model_PDBs"),
        "fireprot_csv": os.path.join(BASE, "data/fireprot/fireprot_upload/csvs/4_fireprotDB_bestpH.csv"),
        "fireprot_splits": os.path.join(BASE, "out/fireprot_splits_nosso.pkl"),
        "fireprot_pdbs": os.path.join(BASE, "data/fireprot/fireprot_upload/pdbs"),
    },
    "training": {"num_workers": 0, "learn_rate": 0.001, "epochs": 100, "lr_schedule": True},
    "model": {"hidden_dims": [64, 32], "subtract_mut": True, "num_final_layers": 2,
              "freeze_weights": True, "load_pretrained": True, "lightattn": True, "lr_schedule": True},
})
os.makedirs(cfg.platform.cache_dir, exist_ok=True)

if args.seed is not None:
    torch.manual_seed(args.seed)

modelo = TransferModelPL.load_from_checkpoint(os.path.join(REPO, "models/thermoMPNN_default.pt"),
                                              cfg=cfg, map_location="cpu").model.eval()
eps = float(getattr(modelo.prot_mpnn.features, "augment_eps", float("nan")))
torch.set_num_threads(16)

SSYM = os.path.join(BASE, "data/ssym_pdbs")
constroi = {
    "mega_test": lambda: MegaScaleDataset(cfg, "test"),
    "fireprot_HF": lambda: FireProtDataset(cfg, "homologue-free"),
    "ssym_dir": lambda: ddgBenchDataset(cfg, pdb_dir=SSYM,
                                        csv_fname=os.path.join(REPO, "data_all/testing/ssym-5fold_clean_dir.csv")),
    "ssym_inv": lambda: ddgBenchDataset(cfg, pdb_dir=SSYM,
                                        csv_fname=os.path.join(REPO, "data_all/testing/ssym-5fold_clean_inv.csv")),
}

resultado = {"tag": args.tag, "repo": args.repo, "seed": args.seed, "augment_eps": eps,
             "torch": torch.__version__, "conjuntos": {}}
print(f"[{args.tag}] repo={args.repo} augment_eps={eps} seed={args.seed}", flush=True)

with torch.no_grad():
    for nome in args.conjuntos.split(","):
        t0 = time.time()
        ds = constroi[nome]()
        rmse, pcc, scc = MeanSquaredError(squared=False), PearsonCorrCoef(), SpearmanCorrCoef()
        linhas = []
        pulados = 0
        for pdb, mutacoes in ds:
            pred, _ = modelo(pdb, mutacoes)
            for mut, saida in zip(mutacoes, pred):
                if mut.ddG is None or saida is None:
                    pulados += 1
                    continue
                p = saida["ddG"].reshape(-1)
                y = mut.ddG.reshape(-1)
                rmse.update(p, y); pcc.update(p, y); scc.update(p, y)
                linhas.append(f"{mut.pdb},{mut.position},{mut.wildtype},{mut.mutation},"
                              f"{y.item():.6f},{p.item():.6f}")
        m = {"n": len(linhas), "pulados": pulados,
             "rmse": round(float(rmse.compute()), 6),
             "pcc": round(float(pcc.compute()), 6),
             "scc": round(float(scc.compute()), 6),
             "segundos": round(time.time() - t0, 1)}
        resultado["conjuntos"][nome] = m
        print(f"[{args.tag}] {nome}: {m}", flush=True)
        io.open(os.path.join(BASE, "out", f"preds_{args.tag}_{nome}.csv"), "w", encoding="utf-8", newline="\n").write(
            "pdb,pos,wt,mut,ddG_exp,ddG_pred\n" + "\n".join(linhas) + "\n")

io.open(os.path.join(BASE, "out", f"metricas_{args.tag}.json"), "w", encoding="utf-8", newline="\n").write(
    json.dumps(resultado, indent=2) + "\n")
