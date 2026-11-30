"""POST HOC (after PREREG) checks on the time slices and hypermodels. Run with python -P."""
import sys, os, io, glob, contextlib
import numpy as np

ROOT = sys.argv[1]
sys.path.insert(0, os.path.join(ROOT, "scripts"))
with contextlib.redirect_stdout(io.StringIO()):
    import slices as S   # re-runs the pre-registered analysis (and its self-check); only its functions are used here
Y, FLAGS, CH = S.Y, S.FLAGS, S.CH


def get(L, i):
    f = sorted(glob.glob(os.path.join(CH, "slice_%dyr" % L, "*.npy")))[i - 1]
    return np.load(f, allow_pickle=False).ravel().astype(float)


def hdi(x, w, m=0.68):
    """Shortest interval with weighted mass m."""
    o = np.argsort(x); x, w = x[o], w[o]
    c = np.concatenate([[0], np.cumsum(w) / w.sum()])
    j = np.searchsorted(c, c[:-1] + m)
    ok = j <= len(x)
    i = np.where(ok)[0]
    k = j[i] - 1
    b = np.argmin(x[k] - x[i])
    return x[i[b]], x[k[b]]


def gdraw(z, rng, n=100000):
    return rng.choice(Y, p=z / z.sum(), size=n)


def fmt(m, lo, hi):
    ok = (round(m, 1), round(hi - m, 1), round(m - lo, 1)) == (2.7, 0.8, 0.7)
    return "%.3f +%.3f -%.3f%s" % (m, hi - m, m - lo, "   <-- rounds to 2.7 +0.8 -0.7" if ok else "")


print("== printed 2.7 +0.8 -0.7: every 6-yr window, authors' KDE grid and raw samples, log-uniform prior, 16/50/84")
hits = 0
for L in (6, 9):
    for i in range(1, len(FLAGS[L]) + 1):
        x = get(L, i)
        z, h = S.kde_grid(x)
        a = [10 ** (v + 15) for v in S.gridq(z, [.16, .5, .84])]
        b = 10 ** (np.percentile(x, [16, 50, 84]) + 15)
        print("  %dyr #%2d  grid %-60s raw %s" % (L, i, fmt(a[1], a[0], a[2]), fmt(b[1], b[0], b[2])))

print("\n== latest window (6yr #13): alternative definitions")
x = get(6, 13)
one = np.ones(len(x))
A = 10 ** (x + 15)
z, h = S.kde_grid(x)
med = np.median(A)
q = np.percentile(A, [2.5, 5, 16, 50, 84, 95, 97.5])
print("  raw quantiles 2.5/5/16/50/84/95/97.5:", np.round(q, 3))
for nm, (lo, hi) in (("HDI in log10 A", tuple(10 ** (np.array(hdi(x, one)) + 15))), ("HDI in A", hdi(A, one))):
    print("  %-34s [%.3f, %.3f]: about median %s" % (nm, lo, hi, fmt(med, lo, hi)))
w = 10 ** (x + 15)
b = S.wq(x, w, [.16, .5, .84]); b = 10 ** (b + 15)
print("  uniform-in-A prior                 ", fmt(b[1], b[0], b[2]))
zu = z * 10.0 ** Y
a = [10 ** (v + 15) for v in S.gridq(zu, [.16, .5, .84])]
print("  uniform-in-A prior, KDE grid       ", fmt(a[1], a[0], a[2]))
for cut in (-17, -16.5, -16, -15.5, -15.25, -15):
    t = 10 ** (np.percentile(x[x > cut], [16, 50, 84]) + 15)
    print("  low tail removed, log10 A > %-7s  " % cut, fmt(t[1], t[0], t[2]), " kept %.3f" % np.mean(x > cut))
for frac in (0.1, 0.25, 0.5):
    t = 10 ** (np.percentile(x[int(frac * len(x)):], [16, 50, 84]) + 15)
    print("  extra burn-in %.0f%%                 " % (100 * frac), fmt(t[1], t[0], t[2]))
sd = A.std()
print("  mean/std in A: %.3f +- %.3f ; log10: %.3f +- %.3f" % (A.mean(), sd, x.mean(), x.std()))
bs = [np.percentile(10 ** (p + 15), 16) for p in np.array_split(x, 10)]
print("  16th percentile in 10 contiguous parts:", np.round(bs, 2))
rng = np.random.default_rng(20261130)
for i in (11, 13):
    zz, _ = S.kde_grid(get(6, i))
    r = []
    for _ in range(200):
        d = 10 ** (np.percentile(gdraw(zz, rng), [15, 16, 50, 84]) + 15)
        r.append(d)
    r = np.array(r)
    print("  #%d: 200 repeats of the script's 100k draws: p15 %s p16 %s p50 %s p84 %s (distinct values)" % (
        (i,) + tuple(np.round(np.unique(np.round(r[:, k], 3)), 3).tolist() for k in range(4))))

print("\n== first 9-yr slice: how many samples lie above log10 A = -14.69 (the 99.8% claim)")
x = get(9, 1)
t = x[x > -14.69]
print("  rows above: %d of %d, distinct values %d: %s" % (len(t), len(x), len(np.unique(t)), np.round(np.unique(t), 4)))
ix = np.where(x > -14.69)[0]
print("  their row indices:", ix.tolist())
z, h = S.kde_grid(x)
zz = z * 10.0 ** Y
c = np.cumsum(zz) / zz.sum()
for y, cc in zip(Y, c):
    if -14.95 < y < -14.6:
        print("   grid y=%.4f A=%.3f CDF=%.5f" % (y, 10 ** (y + 15), cc))

print("\n== lower end of the intermediate limits: is 1.2 on a grid boundary for 6yr #4 and 9yr #3?")
for L, i in ((6, 4), (9, 3)):
    z, h = S.kde_grid(get(L, i))
    zz = z * 10.0 ** Y
    c = np.cumsum(zz) / zz.sum()
    print("  %dyr #%d:" % (L, i), [(round(float(10 ** (y + 15)), 3), round(float(cc), 5)) for y, cc in zip(Y, c) if .93 < cc < .965],
          "p95 over 200 repeats of the draws:", sorted(set(np.round([10 ** (np.percentile(gdraw(zz, rng), 95) + 15) for _ in range(200)], 3).tolist())))

print("\n== script's Savage-Dickey value (1/7 / median density below -16.5, log-uniform) against its hard-coded flags")
for L in (6, 9):
    for i in range(1, len(FLAGS[L]) + 1):
        x = get(L, i)
        z, _ = S.kde_grid(x)
        bf = (1 / 7) / np.median(z[Y <= -16.5])
        print("  %dyr #%2d flag=%-12s BF(log-uniform)=%9.2f  p2.5=%.2f p16=%.2f (log10 A)" % (L, i, "upper limit" if FLAGS[L][i - 1] else "detection", bf, *np.percentile(x, [2.5, 16])))

print("\n== hypermodels: do off-model parameters stay inside their priors?")
for base, kind in (("commonNoise_pl_nocorr_freegam_v_pl_hd_freegam_DE440", "freegam"), ("commonNoise_pl_nocorr_fixgam_v_pl_hd_fixgam_DE440", "fixgam"),
                   ("commonNoise_pl_nocorr_freegam_v_pl_hd_freegam_DE440_BE_BE2", "freegam")):
    c = np.load(os.path.join(CH, "chain_" + base + ".npy"), allow_pickle=False)
    n = [l.strip() for l in open(os.path.join(CH, base + "_pars.txt"))]
    on = c[:, n.index("nmodel")] > 0.5
    top = -14 if kind == "fixgam" else -11
    print(" ", base)
    for m, off in (("hd", ~on), ("nocorr", on)):
        a = c[off, n.index("gw_pl_%s_%s_log10_A" % (m, kind))]
        s = "    %-6s off-model rows %d: log10_A range [%.3f, %.3f], outside [-18, %d]: %d" % (m, off.sum(), a.min(), a.max(), top, ((a < -18) | (a > top)).sum())
        if kind == "freegam":
            g = c[off, n.index("gw_pl_%s_freegam_gamma" % m)]
            s += " ; gamma range [%.3f, %.3f], outside [0, 7]: %d" % (g.min(), g.max(), ((g < 0) | (g > 7)).sum())
        print(s)
