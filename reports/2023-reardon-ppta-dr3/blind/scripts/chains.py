"""Items 1-7 of PREREG: full-PTA chains. numpy only. Run with python -P."""
import sys, os, json, glob
import numpy as np

ROOT = sys.argv[1]
CH = os.path.join(ROOT, "dl/repo/analysis_codes/data/all/chains")


def load(name, pars=None):
    chain = np.load(os.path.join(CH, "chain_" + name + ".npy"), allow_pickle=False, mmap_mode="r")
    names = [l.strip() for l in open(os.path.join(CH, (pars or name) + "_pars.txt"))]
    return chain, names


def iat(x):
    """Integrated autocorrelation time, Geyer initial positive sequence."""
    x = np.asarray(x, float) - np.mean(x)
    n = len(x)
    if n < 10 or x.std() == 0:
        return float("nan")
    f = np.fft.rfft(x, 2 * n)
    acf = np.fft.irfft(f * np.conj(f))[:n]
    acf /= acf[0]
    tau = -1.0
    for k in range(0, n - 1, 2):
        pair = acf[k] + acf[k + 1]
        if pair < 0:
            break
        tau += 2 * pair
    return max(tau, 1.0)


def bm(x, stat):
    """Batch-means MCSE of a statistic, larger of 20 and 50 batches."""
    out = []
    for nb in (20, 50):
        vals = [stat(b) for b in np.array_split(x, nb) if len(b) > 1]
        out.append(np.std(vals, ddof=1) / np.sqrt(len(vals)))
    return max(out)


def hdi(x, mass=0.6827):
    s = np.sort(x)
    k = int(np.ceil(mass * len(s)))
    w = s[k - 1:] - s[:len(s) - k + 1]
    i = np.argmin(w)
    return s[i], s[i + k - 1]


def kde_mode(x):
    h = 0.9 * min(x.std(), np.subtract(*np.percentile(x, [75, 25])) / 1.349) * len(x) ** -0.2
    g = np.linspace(x.min(), x.max(), 400)
    d = sum(np.exp(-0.5 * ((g[:, None] - c[None, :]) / h) ** 2).sum(1) for c in np.array_split(x, 20))
    return g[np.argmax(d)]


def summarise(x, label):
    x = np.asarray(x, float)
    q = lambda p: (lambda b: np.percentile(b, p))
    med, lo, hi = np.percentile(x, [50, 16, 84])
    e = [bm(x, q(50)), bm(x, q(16)), bm(x, q(84))]
    ep = bm(x, lambda b: np.percentile(b, 84) - np.percentile(b, 50))
    em = bm(x, lambda b: np.percentile(b, 50) - np.percentile(b, 16))
    es = bm(x, lambda b: (np.percentile(b, 84) - np.percentile(b, 16)) / 2)
    t = iat(x)
    h = hdi(x)
    r = dict(n=len(x), ess=len(x) / t, median=med, plus=hi - med, minus=med - lo, half=(hi - lo) / 2,
             mcse_med=e[0], mcse_p16=e[1], mcse_p84=e[2], mcse_plus=ep, mcse_minus=em, mcse_half=es,
             mean=x.mean(), sd=x.std(ddof=1), mode=kde_mode(x), hdi_lo=h[0], hdi_hi=h[1])
    print("%-46s n=%5d ESS=%6.0f  med %.4f +%.4f -%.4f (half %.4f) | MCSE med %.4f + %.4f - %.4f half %.4f | mean %.4f sd %.4f | mode %.3f HDI +%.3f -%.3f"
          % (label, len(x), r["ess"], med, r["plus"], r["minus"], r["half"], e[0], ep, em, es, r["mean"], r["sd"],
             r["mode"], h[1] - r["mode"], r["mode"] - h[0]))
    return r


def selfcheck():
    g = np.random.default_rng(20261130)
    x = g.normal(size=20000)
    assert abs(iat(x) - 1) < 0.1
    assert abs(np.diff(hdi(x))[0] - 2) < 0.06
    y = np.zeros(50000)
    n = g.normal(size=50000)
    for i in range(1, 50000):
        y[i] = 0.9 * y[i - 1] + n[i]
    assert 15 < iat(y) < 23   # theory 19


selfcheck()
OUT = {}
print("== files: shape vs names, non-finite, duplicates, constant columns")
for p in sorted(glob.glob(os.path.join(CH, "chain_*.npy"))):
    name = os.path.basename(p)[6:-4]
    c, names = load(name)
    a = np.asarray(c)
    nonfin = int((~np.isfinite(a)).any(1).sum())
    cols = a[:, :-4]
    dupall = len(a) - len(np.unique(cols, axis=0))
    dupcons = int((np.diff(cols, axis=0) == 0).all(1).sum())
    const = int((np.ptp(cols, axis=0) == 0).sum())
    print("%-60s %s %s names=%d cols-4=%d %s nonfinite_rows=%d dup_rows=%d consecutive_dup=%d const_cols=%d"
          % (name, a.dtype, a.shape, len(names), a.shape[1] - 4, "OK" if len(names) == a.shape[1] - 4 else "MISMATCH",
             nonfin, dupall, dupcons, const))
    OUT["file:" + name] = dict(shape=list(a.shape), names=len(names), nonfinite=nonfin, dup=dupall, consecutive=dupcons, const=const)
for extra in ("freespec_chain.npy", "freespec_factorised_rhos.npy"):
    a = np.load(os.path.join(CH, extra), allow_pickle=False)
    print(extra, a.dtype, a.shape, "nonfinite", int((~np.isfinite(a)).sum()))

print("\n== free-index CRN (items 1, 2)")
P = "gw_pl_nocorr_freegam_"
cols = {}
for sse in ("DE440", "DE421", "DE438"):
    c, n = load("commonNoise_pl_nocorr_freegam_" + sse)
    for k in ("gamma", "log10_A"):
        OUT["CRN %s %s" % (sse, k)] = summarise(c[:, n.index(P + k)], "CRN %s %s" % (sse, k))
        cols[sse, k] = np.array(c[:, n.index(P + k)])
x = 10 ** (cols["DE440", "log10_A"] + 15)
OUT["A_e-15"] = summarise(x, "A (1e-15) DE440")
OUT["alpha"] = summarise((3 - cols["DE440", "gamma"]) / 2, "alpha DE440")
for g, e in ((3.87, 0.36), (3.9, 0.4)):
    print("  alpha from rounded gamma %s+-%s: %.4f +- %.4f" % (g, e, (3 - g) / 2, e / 2))
for m, u, d in ((-14.50, .14, .16), (-14.69, .05, .05), (-14.51, .18, .20), (-14.68, .06, .06)):
    f = lambda v: 10 ** (v + 15)
    print("  A from rounded %.2f +%.2f -%.2f: %.4f +%.4f -%.4f e-15" % (m, u, d, f(m), f(m + u) - f(m), f(m) - f(m - d)))

print("\n== 13/3 CRN (item 3)")
c, n = load("commonNoise_pl_nocorr_fixgam_DE440")
v = np.array(c[:, n.index("gw_pl_nocorr_fixgam_log10_A")])
OUT["fix CRN"] = summarise(v, "fixgam DE440 log10_A")
OUT["fix CRN A"] = summarise(10 ** (v + 15), "fixgam DE440 A (1e-15)")

print("\n== hypermodels (items 1s, 3s, 4, 5, 6)")


def bf(ind, label):
    p = ind.mean()
    e = bm(ind.astype(float), np.mean)
    b = p / (1 - p)
    sb = e / (1 - p) ** 2
    print("%-46s n=%d N1=%d N0=%d B=%.4f MCSE=%.4f switches=%d (independent draws would give ~%.0f) ESS=%.0f iid-se=%.4f"
          % (label, len(ind), ind.sum(), (~ind).sum(), b, sb, int((np.diff(ind.astype(int)) != 0).sum()),
             2 * p * (1 - p) * len(ind), len(ind) / iat(ind), np.sqrt(p * (1 - p) / len(ind)) / (1 - p) ** 2))
    return dict(B=b, mcse=sb, n=len(ind), n1=int(ind.sum()))


for base, kind in (("commonNoise_pl_nocorr_freegam_v_pl_hd_freegam_DE440", "free"),
                   ("commonNoise_pl_nocorr_fixgam_v_pl_hd_fixgam_DE440", "fix"),
                   ("commonNoise_pl_nocorr_freegam_v_pl_hd_freegam_DE440_BE_BE2", "freeBE")):
    c, n = load(base)
    nm = np.array(c[:, n.index("nmodel")])
    print(base, "nmodel range", nm.min(), nm.max())
    on = nm > 0.5
    OUT["BF " + kind] = bf(on, "BF HD/CRN " + kind)
    g = "fixgam" if kind == "fix" else "freegam"
    keys = ("log10_A",) if kind == "fix" else ("gamma", "log10_A")
    for k in keys:
        hd = np.array(c[:, n.index("gw_pl_hd_%s_%s" % (g, k))])
        cr = np.array(c[:, n.index("gw_pl_nocorr_%s_%s" % (g, k))])
        OUT["HD on %s %s" % (kind, k)] = summarise(hd[on], "HD on-model %s %s" % (kind, k))
        OUT["HD all %s %s" % (kind, k)] = summarise(hd, "HD ALL ROWS (wrong reading) %s %s" % (kind, k))
        OUT["CRN on %s %s" % (kind, k)] = summarise(cr[~on], "CRN on-model %s %s" % (kind, k))

print("\n== BayesEphem (item 7)")
c, n = load("commonNoise_pl_nocorr_freegam_DE440_BE_BE2")
for k in ("gamma", "log10_A"):
    OUT["BE %s" % k] = summarise(c[:, n.index(P + k)], "BE_BE2 DE440 %s" % k)
c, n = load("commonNoise_pl_nocorr_freegam_v_pl_nocorr_freegam_DE440_BE")
on = np.array(c[:, n.index("nmodel")]) > 0.5
OUT["BF noBE/BE"] = bf(on, "BF (model 2, no BE)/(model 1, BE)")
for k in ("gamma", "log10_A"):
    x = np.array(c[:, n.index(P + k)])
    OUT["noBE rows %s" % k] = summarise(x[on], "v_BE chain, nmodel>0.5 (no BE) %s" % k)
    OUT["BE rows %s" % k] = summarise(x[~on], "v_BE chain, nmodel<0.5 (BE) %s" % k)
    OUT["vBE all %s" % k] = summarise(x, "v_BE chain, all rows %s" % k)
print("-- other SSE with BE (BE_BE2, plus _BE files read by first matching names)")
for sse in ("DE421", "DE438"):
    for suf in ("_BE_BE2", "_BE"):
        nm_ = "commonNoise_pl_nocorr_freegam_%s%s" % (sse, suf)
        c, n = load(nm_)
        for k in ("gamma", "log10_A"):
            i = n.index(P + k)
            summarise(c[:, i], "%s%s %s (col %d)" % (sse, suf, k, i))
print("-- Jupiter orbital elements: central 95%")
for sse in ("DE421", "DE438", "DE440"):
    c, n = load("commonNoise_pl_nocorr_freegam_%s_BE_BE2" % sse)
    for i in range(6):
        x = np.array(c[:, n.index("jup_orb_elements_%d" % i)])
        lo, md, hi = np.percentile(x, [2.5, 50, 97.5])
        print("  %s jup_%d  [%.4g, %.4g] med %.4g %s  (MCSE p2.5 %.2g p97.5 %.2g)" % (
            sse, i, lo, hi, md, "EXCLUDES 0" if lo > 0 or hi < 0 else "", bm(x, lambda b: np.percentile(b, 2.5)), bm(x, lambda b: np.percentile(b, 97.5))))
json.dump(OUT, open(os.path.join(ROOT, "runs/out/chains.json"), "w"), indent=1, default=float)
