# Monta os nossos .pkl de split a partir dos CSV que o repo e o Zenodo ja trazem prontos,
# e confere contra os .pkl dos autores lidos com um Unpickler restrito (nenhum global, nada executa).
import io, os, pickle, sys
import pandas as pd

BASE = "/mnt/e/Ciencia/noturno/2024-dieckhaus-thermompnn"
REPO = os.path.join(BASE, "repo-v1")
OUT = os.path.join(BASE, "out")


# Lista branca: builtins de dado e os tres construtores que o proprio numpy.lib.format aceita.
# Nada mais entra, entao nenhum codigo dos autores roda ao abrir o pkl deles.
PERMITIDO = {
    ("builtins", "list"), ("builtins", "dict"), ("builtins", "set"),
    ("builtins", "str"), ("builtins", "int"),
    ("numpy", "ndarray"), ("numpy", "dtype"),
    ("numpy.core.multiarray", "_reconstruct"), ("numpy.core.multiarray", "scalar"),
}


class UnpicklerSeguro(pickle.Unpickler):
    def find_class(self, module, name):
        if (module, name) in PERMITIDO:
            return getattr(__import__(module, fromlist=[name]), name)
        raise pickle.UnpicklingError(f"recusado: {module}.{name}")


def le_pkl(caminho):
    with io.open(caminho, "rb") as f:
        return UnpicklerSeguro(f).load()


linhas = []

# Megascale: o split de teste sai dos WT_name de mega_test.csv
mega_test = pd.read_csv(os.path.join(REPO, "data_all/testing/mega_test.csv"), usecols=["WT_name"])
teste_csv = sorted(mega_test.WT_name.unique())
autores = le_pkl(os.path.join(REPO, "dataset_splits/mega_splits.pkl"))
teste_pkl = sorted(autores["test"])
linhas.append(f"megascale: {len(teste_csv)} WT_name no CSV de teste, {len(teste_pkl)} no pkl dos autores")
linhas.append(f"megascale: os dois conjuntos sao iguais? {teste_csv == teste_pkl}")
if teste_csv != teste_pkl:
    linhas.append(f"  so no CSV: {sorted(set(teste_csv) - set(teste_pkl))[:10]}")
    linhas.append(f"  so no pkl: {sorted(set(teste_pkl) - set(teste_csv))[:10]}")
linhas.append(f"megascale: treino {len(autores['train'])}, val {len(autores['val'])}, teste intersecta treino? "
              f"{bool(set(teste_csv) & set(autores['train']))}, intersecta val? {bool(set(teste_csv) & set(autores['val']))}")

with io.open(os.path.join(OUT, "mega_splits_nosso.pkl"), "wb") as f:
    pickle.dump({"train": [], "val": [], "test": teste_csv}, f)

# Fireprot: o homologue-free sai do CSV de split do Zenodo
hf = pd.read_csv(os.path.join(BASE, "data/fireprot/fireprot_upload/csvs/splits/fireprot_homologue_free.csv"))
col = "pdb_id_corrected" if "pdb_id_corrected" in hf.columns else hf.columns[0]
hf_csv = sorted(pd.unique(hf[col].dropna()))
fp_autores = le_pkl(os.path.join(REPO, "dataset_splits/fireprot_splits.pkl"))
hf_pkl = sorted(fp_autores["homologue-free"])
linhas.append(f"fireprot HF: {len(hf_csv)} pdb no CSV do Zenodo (coluna {col}), {len(hf_pkl)} no pkl dos autores")
linhas.append(f"fireprot HF: os dois conjuntos sao iguais? {hf_csv == hf_pkl}")
if hf_csv != hf_pkl:
    linhas.append(f"  so no CSV: {sorted(set(hf_csv) - set(hf_pkl))[:10]}")
    linhas.append(f"  so no pkl: {sorted(set(hf_pkl) - set(hf_csv))[:10]}")
linhas.append("fireprot: chaves do pkl " + str(sorted(fp_autores.keys())))

with io.open(os.path.join(OUT, "fireprot_splits_nosso.pkl"), "wb") as f:
    pickle.dump({"train": [], "val": [], "test": [], "homologue-free": hf_pkl or hf_csv}, f)

texto = "\n".join(linhas) + "\n"
io.open(os.path.join(OUT, "splits.txt"), "w", encoding="utf-8", newline="\n").write(texto)
sys.stdout.write(texto)
