# What pandas' default float converter does to corr_lin.tsv, in ULP, and what is in the venv.
import io, math, struct
import pandas as pd

BASE = "/mnt/e/Ciencia/noturno/2025-cassol-alphadiv"
o = io.open(BASE + "/results/ulp.txt", "w", encoding="utf-8", newline="\n")
def p(*a): o.write(" ".join(str(x) for x in a) + "\n"); print(*a)

def bits(x):
    return struct.unpack("<q", struct.pack("<d", x))[0]

default = pd.read_csv(BASE + "/repo/corr_lin.tsv", sep="\t", index_col=0)
trip = pd.read_csv(BASE + "/repo/corr_lin.tsv", sep="\t", index_col=0, float_precision="round_trip")
p("pandas", pd.__version__)
n = 0
for name in default.index:
    a, b = default.loc[name, "r_squared"], trip.loc[name, "r_squared"]
    if a != b:
        n += 1
        p("  %-28s default %r  round_trip %r  ULP %d" % (name, a, b, abs(bits(a) - bits(b))))
p("rows where the default converter differs:", n, "of", len(default))
o.close()
