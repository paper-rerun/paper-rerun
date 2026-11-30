"""Item 8 of PREREG: time slices. numpy only. Run with python -P."""
import sys, os, glob, json
import numpy as np

ROOT = sys.argv[1]
CH = os.path.join(ROOT, "dl/repo/analysis_codes/data/all/chains")
FLAGS = {6: [1, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0], 9: [1, 1, 1, 0, 0, 1, 0, 0, 0, 0]}
Y = np.linspace(-18, -11, 256)


def kde_grid(x):
    """scipy.stats.gaussian_kde(reflected, bw_method=0.01) on Y, in exact form (no binning)."""
    r = np.concatenate((-36 - x, x, -22 - x))
    h = 0.01 * r.std(ddof=1)
    z = np.zeros(len(Y))
    # sorted + window of 8h: the dropped terms are < 1e-14 of the peak
    r.sort()
    for j, y in enumerate(Y):
        a, b = np.searchsorted(r, [y - 8 * h, y + 8 * h])
        z[j] = np.exp(-0.5 * ((r[a:b] - y) / h) ** 2).sum()
    z /= z.sum() * np.mean(np.diff(Y))
    return z, h


def gridq(z, p):
    c = np.cumsum(z) / z.sum()
    return [Y[np.searchsorted(c, q)] for q in p]


def wq(x, w, p):
    o = np.argsort(x)
    x, w = x[o], w[o]
    c = (np.cumsum(w) - 0.5 * w) / w.sum()
    return np.interp(p, c, x)


def selfcheck():
    g = np.random.default_rng(20261130)
    x = g.uniform(-18, -14, 400000)
    # log-uniform on [a,b] reweighted by A is uniform in A: the 95% quantile is 0.95 b
    assert abs(10 ** (wq(x, 10 ** x, [.95])[0] + 14) - 0.95) < 5e-3
    x2 = np.array([-15., -14.5])
    z, h = kde_grid(x2)
    assert abs(Y[np.argmax(z)] + 15) < 0.03 or abs(Y[np.argmax(z)] + 14.5) < 0.03


selfcheck()
OUT = []
for L in (6, 9):
    files = sorted(glob.glob(os.path.join(CH, "slice_%dyr" % L, "*_gw_log10_A.npy")))
    assert len(files) == len(FLAGS[L])
    for i, f in enumerate(files):
        raw = np.load(f, allow_pickle=False)
        x = raw.astype(float).ravel()
        fin = np.isfinite(x)
        ul = bool(FLAGS[L][i])
        mjd0 = 53040 + i * 365.2425
        mid = mjd0 + L * 365.2425 / 2
        year = 2000 + (mid - 51544.5) / 365.25
        z, h = kde_grid(x)
        zlu = z.copy()
        if ul:
            z = z * 10.0 ** Y
        w = 10.0 ** (x + 15) if ul else np.ones(len(x))
        A = gridq(z, [.15, .16, .5, .84, .95, .975, .025])
        B = wq(x, w, [.15, .16, .5, .84, .95])
        C95 = np.percentile(x, 95)                     # log-uniform prior, diagnostic
        wu = 10.0 ** (x + 15)
        Bul_any = wq(x, wu, [.95])[0]                  # uniform-in-A even if unflagged
        zu = zlu * 10.0 ** Y
        Aul_any = gridq(zu, [.95])[0]
        # MCSE of the B 95% limit and of the B median: contiguous batches
        def bmq(p, ww):
            out = []
            for nb in (20, 50):
                v = [10 ** (wq(a, b, [p])[0] + 15) for a, b in zip(np.array_split(x, nb), np.array_split(ww, nb))]
                out.append(np.std(v, ddof=1) / np.sqrt(nb))
            return max(out)
        ess_w = w.sum() ** 2 / (w ** 2).sum()
        r = dict(L=L, i=i + 1, file=os.path.basename(f)[30:41], shape=list(raw.shape), n=len(x), nonfinite=int((~fin).sum()),
                 uniq=len(np.unique(x)), minv=x.min(), maxv=x.max(), flagged=ul, mid_year=year, bw=h,
                 A_ul95=10 ** (A[4] + 15), B_ul95=10 ** (B[4] + 15), B_ul95_mcse=bmq(.95, w),
                 logunif_ul95=10 ** (C95 + 15), A_ul95_unifA=10 ** (Aul_any + 15), B_ul95_unifA=10 ** (Bul_any + 15),
                 A_med=10 ** (A[2] + 15), A_p15=10 ** (A[0] + 15), A_p16=10 ** (A[1] + 15), A_p84=10 ** (A[3] + 15),
                 B_med=10 ** (B[2] + 15), B_p15=10 ** (B[0] + 15), B_p16=10 ** (B[1] + 15), B_p84=10 ** (B[3] + 15),
                 B_med_mcse=bmq(.5, w), B_p16_mcse=bmq(.16, w), B_p84_mcse=bmq(.84, w), weight_ess=ess_w,
                 mass_A_le_14p7=z[Y <= -14.7].sum() / z.sum(), mass_A_le_14p69=z[Y <= -14.69].sum() / z.sum(),
                 mass_B_le_14p69=w[x <= -14.69].sum() / w.sum(), mass_B_le_14p7=w[x <= -14.7].sum() / w.sum(),
                 mass_unw_le_14p69=float(np.mean(x <= -14.69)))
        # MCSE of the weighted mass below -14.69
        ms = []
        for nb in (20, 50):
            v = [b[a <= -14.69].sum() / b.sum() for a, b in zip(np.array_split(x, nb), np.array_split(w, nb))]
            ms.append(np.std(v, ddof=1) / np.sqrt(nb))
        r["mass_B_mcse"] = max(ms)
        OUT.append(r)
        print("%dyr #%2d %s mid %.2f %s shape=%s nonfin=%d uniq=%d range[%.3f,%.3f] bw=%.4f | UL95: A %.4f B %.4f(+-%.4f) logU %.4f | unifA-any: A %.4f B %.4f"
              % (L, i + 1, r["file"], year, "UL " if ul else "det", raw.shape, r["nonfinite"], r["uniq"], x.min(), x.max(), h,
                 r["A_ul95"], r["B_ul95"], r["B_ul95_mcse"], r["logunif_ul95"], r["A_ul95_unifA"], r["B_ul95_unifA"]))
        print("      med A %.3f [15 %.3f | 16 %.3f | 84 %.3f]  B %.3f(+-%.3f) [15 %.3f | 16 %.3f(+-%.3f) | 84 %.3f(+-%.3f)]  mass<=-14.7 A %.5f B %.5f ; <=-14.69 A %.5f B %.5f(+-%.5f) unweighted %.5f ; weight-ESS %.0f"
              % (r["A_med"], r["A_p15"], r["A_p16"], r["A_p84"], r["B_med"], r["B_med_mcse"], r["B_p15"], r["B_p16"], r["B_p16_mcse"],
                 r["B_p84"], r["B_p84_mcse"], r["mass_A_le_14p7"], r["mass_B_le_14p7"], r["mass_A_le_14p69"], r["mass_B_le_14p69"], r["mass_B_mcse"],
                 r["mass_unw_le_14p69"], ess_w))

print("\n== intermediate windows")
sets = {
    "PRIMARY flagged, centre in [2010,2013)": lambda r: r["flagged"] and 2010 <= r["mid_year"] < 2013,
    "flagged, centre in [2010,2012]": lambda r: r["flagged"] and 2010 <= r["mid_year"] <= 2012,
    "flagged 6yr, [2010,2013)": lambda r: r["flagged"] and r["L"] == 6 and 2010 <= r["mid_year"] < 2013,
    "flagged 9yr, [2010,2013)": lambda r: r["flagged"] and r["L"] == 9 and 2010 <= r["mid_year"] < 2013,
    "all flagged": lambda r: r["flagged"],
    "any flag, [2010,2013), uniform-A limit": lambda r: 2010 <= r["mid_year"] < 2013,
}
for k, f in sets.items():
    s = [r for r in OUT if f(r)]
    print("%-42s A min %.3f max %.3f | B min %.3f max %.3f | %s" % (
        k, min(r["A_ul95_unifA"] for r in s), max(r["A_ul95_unifA"] for r in s),
        min(r["B_ul95_unifA"] for r in s), max(r["B_ul95_unifA"] for r in s), ["%d#%d" % (r["L"], r["i"]) for r in s]))
print("grid spacing in A near 1.2e-15: %s e-15" % [round(10 ** (y + 15), 3) for y in Y if -15.0 < y < -14.80])
json.dump(OUT, open(os.path.join(ROOT, "runs/out/slices.json"), "w"), indent=1, default=float)
