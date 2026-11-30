"""Vector content of the paper's log10_A_time_uniformul2.pdf (read as data, nothing is executed).
The y scale comes from the 5 major y ticks of each panel (-18..-14); the x scale from the window centres.
Compares the plotted 95% bars (blue windows) with the shipped slice files. POST HOC except for the dashed line.
Run with python -P (numpy needed)."""
import sys, os, re, zlib, glob
import numpy as np

ROOT = sys.argv[1]
raw = open(os.path.join(ROOT, "dl/paper/src/log10_A_time_uniformul2.pdf"), "rb").read()
best = b""
for m in re.finditer(rb"stream\r?\n(.*?)\r?\nendstream", raw, re.S):
    try:
        s = zlib.decompress(m.group(1))
    except zlib.error:
        continue
    if len(s) > len(best) and b" m\n" in s and b" l\n" in s:
        best = s
open(os.path.join(ROOT, "runs/out/fig_slices_stream.txt"), "wb").write(best)
L = best.decode("latin1").split("\n")
seg = []
for a, b, c in zip(L, L[1:], L[2:]):
    if a.endswith(" m") and b.endswith(" l") and not c.endswith(" l"):
        seg.append(tuple(map(float, a.split()[:2] + b.split()[:2])))

CH = os.path.join(ROOT, "dl/repo/analysis_codes/data/all/chains")
for panel, (y0, y1) in (("6", (316, 589)), ("9", (35, 308))):
    s = [q for q in seg if y0 <= min(q[1], q[3]) and max(q[1], q[3]) <= y1]
    ticks = sorted({q[1] for q in s if abs(q[1] - q[3]) < 1e-6 and abs(abs(q[0] - q[2]) - 3.5) < 0.01})
    assert len(ticks) == 5
    scale = (ticks[4] - ticks[0]) / 4
    lg = lambda y: -18 + (y - ticks[0]) / scale
    full = [q for q in s if abs(q[1] - q[3]) < 1e-6 and q[2] - q[0] > 300]
    special = [q[1] for q in full if min(abs(q[1] - t) for t in ticks) > 0.5 and -17.9 < lg(q[1]) < -14.01]
    print("panel %s yr: horizontal reference lines at log10 A = %s  (A = %s e-15)" % (
        panel, [round(lg(y), 4) for y in special], [round(10 ** (lg(y) + 15), 3) for y in special]))
    xticks = sorted({q[0] for q in s if abs(q[0] - q[2]) < 1e-6 and abs(abs(q[1] - q[3]) - 3.5) < 0.01})
    xs = (xticks[-1] - xticks[0]) / (len(xticks) - 1)            # points per tick interval
    yr_per_tick = 2.0
    bars = sorted(q for q in s if abs(q[0] - q[2]) < 1e-6 and abs(q[1] - q[3]) < 260 and abs(q[1] - q[3]) > 4
                  and min(abs(q[0] - t) for t in xticks) > 0.01)
    files = sorted(glob.glob(os.path.join(CH, "slice_%syr" % panel, "*.npy")))
    print("  x ticks: %d, %.3f pt apart" % (len(xticks), xs))
    for b in bars:
        year = 2006 + (b[0] - xticks[0]) / xs * yr_per_tick
        i = round(year - (2004.1 + int(panel) / 2)) + 1
        x = np.load(files[i - 1], allow_pickle=False).ravel()
        p = np.percentile(x, [2.5, 97.5])
        print("  bar at year %.2f -> window #%d: figure [%.3f, %.3f]  shipped file p2.5/p97.5 [%.3f, %.3f]  (grid step 0.0275)" % (
            year, i, lg(b[1]), lg(b[3]), p[0], p[1]))
