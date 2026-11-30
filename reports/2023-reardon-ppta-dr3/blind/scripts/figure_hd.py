"""POST HOC: read the markers in the paper's per-pulsar HD figure and fit them against each KDE setup.
Run with python -B -P after posthoc_pairwise.py (which saves the stream)."""
import sys, os, io, re, contextlib
import numpy as np

ROOT = sys.argv[1]
sys.path.insert(0, os.path.join(ROOT, "scripts"))
with contextlib.redirect_stdout(io.StringIO()):
    import pairwise as W

t = open(os.path.join(ROOT, "runs/out/fig_hd_stream.txt"), "rb").read().decode("latin1")
names = re.findall(r"\((J\d{4})[^)]*?(\d{4})\) Tj", t)
names = ["".join(n) for n in names]
order = [next(p for p in W.PSRS if p[:5] == n[:5]) for n in names][:30]
print("pulsars on the x axis:", len(order), order[:3], "...", order[-3:])
series, x, y, last = [], 0, 0, None
for m in re.finditer(r"1 0 0 1 (-?[\d.]+) (-?[\d.]+) cm /(M\d+) Do", t):
    dx, dy, mk = float(m.group(1)), float(m.group(2)), m.group(3)
    if last != mk or abs(dx - 23.76) > 0.01:   # first marker of a new series is an absolute position
        series.append((mk, []))
        x, y = dx, dy
    else:
        x, y = x + dx, y + dy
    series[-1][1].append(y)
    last = mk
print("marker series:", [(k, len(v)) for k, v in series])
data = [np.array(v) for k, v in series if len(v) == 30]
assert len(data) == 2
ix = [W.PSRS.index(p) for p in order]
res = []
for i0, i1, lab in ((0, 1, "first=varied, second=fixed"), (1, 0, "first=fixed, second=varied")):
    for kern in ("gaussian", "epa"):
        for bw in ("0.274", "silverman"):
            v = np.array(W.perpsr["varied", bw, kern])[ix]
            f = np.array(W.perpsr["fixed", bw, kern])[ix]
            X = np.concatenate([v, f])
            Yv = np.concatenate([data[i0], data[i1]])
            a, b = np.polyfit(X, Yv, 1)
            r = (Yv - (a * X + b)) / a          # residual in log10 LR
            res.append((r.std(), np.abs(r).max(), lab, kern, bw, a))
for r in sorted(res):
    print("rms residual %.4f  max %.4f (log10 LR)  %-28s %-8s %-9s slope %.1f pt/dex" % r)
slope = sorted(res)[0][5]
d = np.abs(data[0] - data[1]) / abs(slope)
o = np.argsort(-d)
print("figure itself: largest |difference| between the two series (log10 LR):", [(order[k], round(float(d[k]), 3)) for k in o[:5]])
