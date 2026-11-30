"""Item 9 of PREREG: pairwise correlations, sky scrambles, n_eff. numpy only. Run with python -P."""
import sys, os, json, re
import numpy as np

ROOT = sys.argv[1]
PW = os.path.join(ROOT, "dl/repo/analysis_codes/pairwise")
src = open(os.path.join(PW, "correlations_utils_ipta.py")).read()
PSRS = re.findall(r"'(J\d{4}[+-]\d{4})'", src)
assert len(PSRS) == 30
IA, IB = map(np.array, zip(*[(i, j) for i in range(30) for j in range(i)]))   # get_pairs order
NP = len(IA)
assert NP == 435
YF = np.linspace(-0.99, 0.99, 256)
L10 = np.log(10)


def hd(c):
    """HD ORF from the cosine of the separation, 0.5 at zero separation (off-diagonal convention)."""
    x = (1 - np.clip(c, -1, 1)) / 2
    with np.errstate(divide="ignore", invalid="ignore"):
        t = np.where(x > 0, x * np.log(x), 0.0)
    return 0.5 - x / 4 + 1.5 * t


def load(kind, kern, bw):
    tag = "fixA" if kind == "fixed" else "reweight_more1713"
    out = []
    for i in range(1, NP + 1):
        with np.load(os.path.join(PW, "corr_chains", "%d_corr_hd_%s_%s_%s.npz" % (i, tag, kern, bw)), allow_pickle=False) as d:
            out.append((d["arr_1"].squeeze().astype(float), d["arr_0"].squeeze().astype(float)))
    return out


def resample(raw):
    P = np.array([np.interp(YF, g, d) for g, d in raw])
    P /= P.sum(1, keepdims=True) * np.mean(np.diff(YF))
    return P


dy = YF[1] - YF[0]
ROW = np.arange(NP)


def lookup(P, v):
    """Linear interpolation of row k of P at v[..., k], on the YF grid."""
    t = (v - YF[0]) / dy
    j = np.clip(t.astype(int), 0, 254)
    f = t - j
    return P[ROW, j] * (1 - f) + P[ROW, j + 1] * f


def mirror_cdf_coeffs(ck):
    K = len(ck) - 1
    ks = np.arange(1, K + 1)
    g = np.linspace(-1, 1, 4001)
    u = np.pi * (g + 1) / 2
    cdf = (g + 1) / 2 + sum(ck[k] * np.sin(k * u) * 2 / (k * np.pi) for k in ks)
    return g, cdf


def coeffs(g, d, K):
    # Least-squares cosine fit at interior points. A plain sum has an O(dy) edge error that deconvolution magnifies.
    ok = (np.abs(g) < 1) & (d > 0)
    kk = np.arange(21)
    B = np.cos(kk[None, :] * np.pi * (g[ok][:, None] + 1) / 2)
    a = np.linalg.lstsq(B, d[ok], rcond=None)[0]
    return (a / (2 * a[0]))[:K + 1] * np.where(np.arange(K + 1) == 0, 2, 1)


def half68(g, cdf):
    cdf = np.maximum.accumulate(cdf)
    q = np.interp([.16, .84], cdf / cdf[-1], g)
    return (q[1] - q[0]) / 2


def dens_sd(g, cdf):
    p = np.diff(cdf)
    m = (g[1:] + g[:-1]) / 2
    mu = (p * m).sum()
    return np.sqrt((p * (m - mu) ** 2).sum())


def neff(s):
    s = np.asarray(s)
    return (s ** -2.0).sum() ** 2 / (s ** -4.0).sum()


def deconv(g, d, h, K=9):
    ck = coeffs(g, d, K)
    ck = ck / np.exp(-0.5 * (np.arange(K + 1) * np.pi * h / 2) ** 2)
    gg, cdf = mirror_cdf_coeffs(ck)
    return gg, cdf


def selfcheck():
    assert abs(hd(np.array(1.0)) - 0.5) < 1e-12
    assert abs(hd(np.array(-1.0)) - 0.25) < 1e-12
    g = np.random.default_rng(20261130)
    # deconvolution check on truncated-normal samples, smoothed as the authors do
    print("== self-check of the deconvolution (truth vs recovered)")
    gg = np.linspace(-1, 1, 1400)
    for mu, sd in ((0.1, .28), (-.2, .4), (.5, .45), (0, .8)):
        x = g.normal(mu, sd, 60000)
        x = x[np.abs(x) < 1][:20000]
        h = 0.274
        d = np.zeros(len(gg))
        for c in (x, 2 - x, -2 - x):
            hist, e = np.histogram(c, bins=2400, range=(-3, 3))
            m = (e[1:] + e[:-1]) / 2
            d += (np.exp(-0.5 * ((gg[:, None] - m[None]) / h) ** 2) * hist[None]).sum(1)
        raw = (np.percentile(x, 84) - np.percentile(x, 16)) / 2
        q, cdf = deconv(gg, d, h)
        kd = half68(gg, np.cumsum(d))
        print("  mu=%.1f sd=%.2f: sample s68=%.4f std=%.4f | KDE s68=%.4f | deconvolved s68=%.4f std=%.4f" % (
            mu, sd, raw, x.std(), kd, half68(q, cdf), dens_sd(q, cdf)))
        assert abs(half68(q, cdf) - raw) < 0.02 and abs(dens_sd(q, cdf) - x.std()) < 0.01


selfcheck()
OUT = {}

pos = json.load(open(os.path.join(PW, "positions.json")))
print("\npositions.json: %d entries, norms min/max %.8f %.8f" % (len(pos), min(np.linalg.norm(v) for v in pos.values()), max(np.linalg.norm(v) for v in pos.values())))
R = np.array([pos[p] for p in PSRS])
C0 = np.einsum("ij,ij->i", R[IA], R[IB])
G0 = hd(C0)
sep = np.degrees(np.arccos(np.clip(C0, -1, 1)))
print("pair counts in 8 bins:", np.histogram(sep, bins=np.linspace(0, 180, 9))[0].tolist())

scr = np.load(os.path.join(PW, "scrambles_02_ppta.npz"), allow_pickle=False)
print("scramble npz:", scr.files)
for k in scr.files:
    a = scr[k]
    print("   %s dtype=%s shape=%s" % (k, a.dtype, a.shape))
TH, PH = scr["thetas"], scr["phis"]
NS = len(TH)
X = np.stack([np.cos(PH) * np.sin(TH), np.sin(PH) * np.sin(TH), np.cos(TH)], axis=-1)
Cs = np.einsum("sik,sik->si", X[:, IA], X[:, IB])
Gs = hd(Cs)
print("skies:", NS, "non-finite HD values:", int((~np.isfinite(Gs)).sum()), "duplicate skies:", NS - len(np.unique(TH, axis=0)))

print("\n== statistic, scrambles and p-values (PRIMARY: authors' method)")
perpsr = {}
dens = {}
for kern in ("gaussian", "epa"):
    for bw in ("0.274", "silverman"):
        for kind in ("varied", "fixed"):
            raw = load(kind, kern, bw)
            dens[kind, kern, bw] = raw
            bad = sum((~np.isfinite(d)).any() or (d < 0).any() for _, d in raw)
            areas = np.array([np.trapezoid(d, g) for g, d in raw])
            P = resample(raw)
            zero = np.log(lookup(P, np.zeros(NP)))
            term = np.log(lookup(P, G0)) - zero
            ts = term.sum()
            T = np.concatenate([(np.log(lookup(P, b)) - zero).sum(1) for b in np.array_split(Gs, 50)])
            # direct reading on the original grid
            tsd = sum(np.log(np.interp(G0[k], *raw[k])) - np.log(np.interp(0.0, *raw[k])) for k in range(NP))
            fn = "likelihood_ratios_%s_scrambles_02_ppta_%s%s.npy" % (bw, kern, "_reweight" if kind == "varied" else "")
            st = np.load(os.path.join(PW, fn), allow_pickle=False)
            mine = T[1:10000]   # the script's loop: skies 0..9999, with sky 0 not stored
            same = st.shape == mine.shape
            dmax = np.abs(st - mine).max() if same else float("nan")
            corr = np.corrcoef(st, mine)[0, 1] if same else float("nan")
            p_st = float((st > ts).mean())
            p_me = float((mine > ts).mean())
            p_all = float((T[:10000] > ts).mean())
            p_10001 = float((T > ts).mean())
            k = int((mine > ts).sum())
            key = "%s %s %s" % (kind, kern, bw)
            OUT[key] = dict(log10_LR=ts / L10, log10_LR_direct=tsd / L10, p_stored=p_st, p_recomputed=p_me, p_all_10000=p_all, p_all_10001=p_10001,
                            p_plus1=(k + 1) / (len(mine) + 1), mcse=np.sqrt(p_me * (1 - p_me) / len(mine)), stored_n=len(st),
                            max_abs_diff=dmax, corr=corr, stored_mean=st.mean() / L10, mine_mean=mine.mean() / L10, bad=int(bad))
            print("%-28s log10LR %.4f (orig-grid %.4f) | p stored %.5f recomputed %.5f (+-%.5f) all-skies %.5f (k+1)/(N+1) %.5f | stored n=%d max|diff| ln %.3g corr %.6f | mean log10 stored %.3f mine %.3f | area %.4f-%.4f bad=%d"
                  % (key, ts / L10, tsd / L10, p_st, p_me, OUT[key]["mcse"], p_all, OUT[key]["p_plus1"], len(st), dmax, corr, st.mean() / L10,
                     mine.mean() / L10, areas.min(), areas.max(), bad))
            if True:
                perpsr[kind, bw, kern] = [term[(IA == a) | (IB == a)].sum() / L10 for a in range(30)]

print("\n== per-pulsar log10 LR (29 pairs each), gaussian")
print("%-12s %8s %8s %8s | %8s %8s" % ("pulsar", "varied", "fixed", "|diff|", "var-silv", "fix-silv"))
o = np.argsort(-np.abs(np.array(perpsr["varied", "0.274", "gaussian"]) - np.array(perpsr["fixed", "0.274", "gaussian"])))
for a in o:
    v, f = perpsr["varied", "0.274", "gaussian"][a], perpsr["fixed", "0.274", "gaussian"][a]
    print("%-12s %8.3f %8.3f %8.3f | %8.3f %8.3f" % (PSRS[a], v, f, abs(v - f), perpsr["varied", "silverman", "gaussian"][a], perpsr["fixed", "silverman", "gaussian"][a]))
for kern in ("gaussian", "epa"):
    for bw in ("0.274", "silverman"):
        dd = np.abs(np.array(perpsr["varied", bw, kern]) - np.array(perpsr["fixed", bw, kern]))
        oo = np.argsort(-dd)
        print("  largest |varied - fixed| %-8s %-9s: %s ; J1744-1134 rank %d of 30" % (
            kern, bw, [(PSRS[a], round(float(dd[a]), 3)) for a in oo[:3]], list(oo).index(PSRS.index("J1744-1134")) + 1))
OUT["perpsr"] = {p: dict(varied=perpsr["varied", "0.274", "gaussian"][a], fixed=perpsr["fixed", "0.274", "gaussian"][a]) for a, p in enumerate(PSRS)}

print("\n== stored orfs / matchs against mine")
print("orfs: max |stored - mine| = %.3g" % np.abs(scr["orfs"] - Gs).max())
ms = scr["matchs"]
print("matchs: min %.4f max %.4f mean %.4f first five %s" % (ms.min(), ms.max(), ms.mean(), np.round(ms[:5], 4).tolist()))
print("\n== scramble independence: match statistic on HD vectors")
U = Gs / np.linalg.norm(Gs, axis=1, keepdims=True)
u0 = G0 / np.linalg.norm(G0)
m0 = U @ u0
mx, mn, n02, na02, tot = -9, 9, 0, 0, 0
for i in range(0, NS, 500):
    M = U[i:i + 500] @ U.T
    iu = np.arange(i, min(i + 500, NS))[:, None] < np.arange(NS)[None, :]
    v = M[iu]
    if v.size == 0:
        continue
    mx, mn = max(mx, v.max()), min(mn, v.min())
    n02 += int((v > 0.2).sum()); na02 += int((np.abs(v) > 0.2).sum()); tot += v.size
print("sky-sky: max %.4f min %.4f ; fraction > 0.2: %.6f ; |.| > 0.2: %.6f ; pairs %d" % (mx, mn, n02 / tot, na02 / tot, tot))
print("sky-real: max %.4f min %.4f ; fraction > 0.2: %.5f ; |.| > 0.2: %.5f" % (m0.max(), m0.min(), (m0 > .2).mean(), (np.abs(m0) > .2).mean()))
OUT["match"] = dict(max=mx, min=mn, frac=n02 / tot, frac_abs=na02 / tot, real_max=m0.max(), real_min=m0.min(), real_frac_abs=float((np.abs(m0) > .2).mean()))

print("\n== n_eff (printed 355) - raw samples are not published, see PREREG")
for kind in ("fixed", "varied"):
    for bw in ("0.274", "silverman"):
        raw = dens[kind, "gaussian", bw]
        s = [half68(g, np.cumsum(d)) for g, d in raw]
        sd = [np.sqrt(np.average(g ** 2, weights=d) - np.average(g, weights=d) ** 2) for g, d in raw]
        print("(a) KDE densities %-7s %-9s n_eff(s68)=%.1f n_eff(std)=%.1f ; s68 min/med/max %.3f %.3f %.3f ; std min %.4f" % (
            kind, bw, neff(s), neff(sd), min(s), np.median(s), max(s), min(sd)))
        OUT["neff_kde %s %s" % (kind, bw)] = dict(s68=neff(s), std=neff(sd))
for kind in ("fixed", "varied"):
    for K in (7, 9, 11):
        s, sd, neg = [], [], 0
        for g, d in dens[kind, "gaussian", "0.274"]:
            q, cdf = deconv(g, d, 0.274, K)
            neg += int((np.diff(cdf) < -1e-9).any())
            s.append(half68(q, cdf)); sd.append(dens_sd(q, cdf))
        print("(b) deconvolved   %-7s K=%-2d%s n_eff(s68)=%.1f n_eff(std)=%.1f ; s68 min/med/max %.3f %.3f %.3f ; std min %.4f ; pairs with a negative lobe %d" % (
            kind, K, " PRIMARY" if K == 9 else "", neff(s), neff(sd), min(s), np.median(s), max(s), min(sd), neg))
        if K == 9:
            OUT["neff_deconv %s" % kind] = dict(s68=neff(s), std=neff(sd), min_std=min(sd))
            np.save(os.path.join(ROOT, "runs/out/s68_%s.npy" % kind), np.array(s))
json.dump(OUT, open(os.path.join(ROOT, "runs/out/pairwise.json"), "w"), indent=1, default=float)
