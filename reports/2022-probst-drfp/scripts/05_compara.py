# Reads the authors' own stdout and turns it into the verdict table.
# Their script prints, in this order: seven "<frac>% <mean> <stdev>" lines for the random
# splits, four "Test <n> <mean> <stdev>" lines for the out-of-sample tests, then ten
# "Test <n> <r2>" lines and one "Test average: <mean> <stdev>" for Suzuki-Miyaura.
# The two sections both say "Test", so we split on where the Suzuki part begins.
# Default input is out/treino_completo.log, the two raw logs concatenated (Table 2 then Suzuki):
#   grep -v "FutureWarning\|from pandas import" out/suzuki.log > /tmp/suz.clean
#   cat out/treino_manuscript.log /tmp/suz.clean > out/treino_completo.log
# Feeding it treino_manuscript.log alone silently drops C14 back to "nao medida".
import io, json, re, sys

ROOT = "/mnt/e/Ciencia/noturno/2022-probst-drfp"
claims = json.load(io.open(f"{ROOT}/claims.json", encoding="utf-8"))["claims"]

FRAC_TO_CLAIM = {"69.9": "C1", "50.0": "C2", "30.0": "C3", "20.0": "C4",
                 "10.0": "C5", "5.0": "C6", "2.5": "C7"}
TEST_TO_CLAIM = {"1": "C8", "2": "C9", "3": "C10", "4": "C11"}


def parse(path):
    nosso = {}
    suzuki_splits = []
    secao = "cv"
    for line in io.open(path, encoding="utf-8", errors="replace"):
        line = line.strip()
        m = re.match(r"^([\d.]+)% ([\d.eE+-]+) ([\d.eE+-]+)$", line)
        if m:
            # their print leaves the float as is, so 69.9% comes out 69.89999999999999%
            frac = "%.1f" % float(m.group(1))
            nosso[FRAC_TO_CLAIM[frac]] = (float(m.group(2)), float(m.group(3)))
            continue
        m = re.match(r"^Test ([1-9]|10) ([\d.eE+-]+) ([\d.eE+-]+)$", line)
        if m and secao == "cv":
            # four means with a stdev: still the Buchwald-Hartwig tests
            nosso[TEST_TO_CLAIM[m.group(1)]] = (float(m.group(2)), float(m.group(3)))
            if m.group(1) == "4":
                secao = "suzuki"
            continue
        m = re.match(r"^Test ([\d]+) ([\d.eE+-]+)$", line)
        if m:
            suzuki_splits.append(float(m.group(2)))
            continue
        m = re.match(r"^Test average: ([\d.eE+-]+) ([\d.eE+-]+)$", line)
        if m:
            nosso["C14"] = (float(m.group(1)), float(m.group(2)))
    return nosso, suzuki_splits


def veredito(nosso, impresso, casas):
    d = round(nosso, casas)
    i = round(impresso, casas)
    passo = 10 ** -casas
    if abs(d - i) < passo / 2:
        return "reproduz", d
    if abs(d - i) < passo * 1.5:
        return "perto", d
    return "nao reproduz", d


def main(path):
    nosso, suzuki = parse(path)
    # The two averages of Table 2 are computed from the eleven rows, as the caption says.
    onze = [nosso[f"C{i}"][0] for i in range(1, 12) if f"C{i}" in nosso]
    quatro = [nosso[f"C{i}"][0] for i in range(8, 12) if f"C{i}" in nosso]
    if len(quatro) == 4:
        nosso["C12"] = (sum(quatro) / 4, None)
    if len(onze) == 11:
        nosso["C13"] = (sum(onze) / 11, None)
    nosso["C15"] = (3955, None)

    linhas = ["| claim | onde | artigo | +- | nosso | arred. | veredito | dentro do +- |",
              "|---|---|---|---|---|---|---|---|"]
    for cid in [f"C{i}" for i in range(1, 16)]:
        c = claims[cid]
        if cid not in nosso:
            linhas.append(f"| {cid} | {c['onde']} | {c['valor']} | {c['erro']} | nao medida | - | nao medida | - |")
            continue
        v, _ = nosso[cid]
        ver, arred = veredito(v, c["valor"], c["casas"])
        dentro = "sim" if abs(v - c["valor"]) <= c["erro"] else "nao"
        linhas.append(f"| {cid} | {c['onde']} | {c['valor']} | {c['erro']} | {v:.6f} | {arred} | {ver} | {dentro} |")
    out = "\n".join(linhas)
    if suzuki:
        out += "\n\nSuzuki-Miyaura, os dez splits: " + ", ".join(f"{x:.6f}" for x in suzuki)
    print(out)
    io.open(f"{ROOT}/out/comparacao.md", "w", encoding="utf-8", newline="\n").write(out + "\n")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else f"{ROOT}/out/treino_completo.log")
