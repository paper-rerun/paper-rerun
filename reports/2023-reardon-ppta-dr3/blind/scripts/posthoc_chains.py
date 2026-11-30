"""POST HOC (after PREREG) checks on the chains. Run with python -P."""
import sys, os
import numpy as np

ROOT = sys.argv[1]
CH = os.path.join(ROOT, "dl/repo/analysis_codes/data/all/chains")
P = "gw_pl_nocorr_freegam_"


def load(n):
    return (np.load(os.path.join(CH, "chain_" + n + ".npy"), allow_pickle=False),
            [l.strip() for l in open(os.path.join(CH, n + "_pars.txt"))])


print("== DE438 duplicate rows")
c, n = load("commonNoise_pl_nocorr_freegam_DE438")
_, first, inv = np.unique(c[:, :-4], axis=0, return_index=True, return_inverse=True)
inv = inv.ravel()
f = first[inv]
dup = np.where(f != np.arange(len(c)))[0]
off = dup - f[dup]
u, k = np.unique(off, return_counts=True)
o = np.argsort(-k)[:6]
print("  most common (row - first copy) offsets:", [(int(u[i]), int(k[i])) for i in o])
far = dup[off > 5]
if len(far):
    print("  far duplicates: %d rows, copies span rows %d-%d, originals span %d-%d" % (len(far), far.min(), far.max(), f[far].min(), f[far].max()))
keep = np.sort(first)
for k_ in ("gamma", "log10_A"):
    x = c[:, n.index(P + k_)]
    a, b = np.percentile(x, [16, 50, 84]), np.percentile(x[keep], [16, 50, 84])
    print("  %s 16/50/84 all %s  duplicates removed %s" % (k_, np.round(a, 4), np.round(b, 4)))

print("\n== low-amplitude excursions: log10 A < -15.5, and where they sit")
for name in ("commonNoise_pl_nocorr_freegam_DE440", "commonNoise_pl_nocorr_freegam_DE421", "commonNoise_pl_nocorr_freegam_DE438",
             "commonNoise_pl_nocorr_freegam_v_pl_nocorr_freegam_DE440_BE", "commonNoise_pl_nocorr_freegam_DE440_BE_BE2"):
    c, n = load(name)
    x = c[:, n.index(P + "log10_A")]
    w = np.where(x < -15.5)[0]
    runs = np.split(w, np.where(np.diff(w) > 1)[0] + 1) if len(w) else []
    big = sorted(((len(r), int(r[0]), int(r[-1])) for r in runs), reverse=True)[:3]
    print("  %-62s %d rows (%.2f%%), min %.2f, longest runs (len, first, last): %s ; lnpost there %.1f vs overall median %.1f" % (
        name, len(w), 100 * len(w) / len(x), x.min(), big, np.median(c[w, -4]) if len(w) else np.nan, np.median(c[:, -4])))

print("\n== which model has BayesEphem in the v_..._BE hypermodel? Off-model parameters should look like their prior")
c, n = load("commonNoise_pl_nocorr_freegam_v_pl_nocorr_freegam_DE440_BE")
on = c[:, n.index("nmodel")] > 0.5
for p in ("jup_orb_elements_1", "jup_orb_elements_3", "frame_drift_rate", "d_jupiter_mass"):
    x = c[:, n.index(p)]
    print("  %-20s nmodel>0.5: sd %.3g range [%.3g, %.3g] | nmodel<0.5: sd %.3g range [%.3g, %.3g]" % (
        p, x[on].std(), x[on].min(), x[on].max(), x[~on].std(), x[~on].min(), x[~on].max()))
b, nb = load("commonNoise_pl_nocorr_freegam_DE440_BE_BE2")
print("  for reference, BE_BE2 single-model posterior: jup_1 sd %.3g, jup_3 sd %.3g" % (
    b[:, nb.index("jup_orb_elements_1")].std(), b[:, nb.index("jup_orb_elements_3")].std()))
print("  (the enterprise prior on jup_orb_elements is Uniform(-0.05, 0.05), sd 0.0289)")

print("\n== item 4: gamma for HD, split in halves and thirds of the file, and alternative cuts")
c, n = load("commonNoise_pl_nocorr_freegam_v_pl_hd_freegam_DE440")
nm = c[:, n.index("nmodel")]
g = c[:, n.index("gw_pl_hd_freegam_gamma")]
on = nm > 0.5
for parts in (2, 3):
    print("  %d parts: medians" % parts, [round(float(np.median(g[ix][on[ix]])), 4) for ix in np.array_split(np.arange(len(g)), parts)],
          "; B", [round(float(on[ix].mean() / (1 - on[ix].mean())), 3) for ix in np.array_split(np.arange(len(g)), parts)])
for burn in (0.25, 0.5):
    s = int(burn * len(g))
    q = np.percentile(g[s:][on[s:]], [16, 50, 84])
    print("  extra burn-in %.0f%%: median %.4f +%.4f -%.4f ; B %.3f" % (100 * burn, q[1], q[2] - q[1], q[1] - q[0], on[s:].mean() / (1 - on[s:].mean())))
pooled = np.concatenate([g[on], c[~on, n.index("gw_pl_nocorr_freegam_gamma")]])
print("  active-model gamma, both models pooled: %.4f ; unique on-model rows only: %.4f" % (
    np.median(pooled), np.median(np.unique(c[on, n.index("gw_pl_hd_freegam_gamma")]))))
c2, n2 = load("commonNoise_pl_nocorr_fixgam_v_pl_hd_fixgam_DE440")
o2 = c2[:, n2.index("nmodel")] > 0.5
for parts in (2, 3):
    print("  fixed index, %d parts: B" % parts, [round(float(o2[ix].mean() / (1 - o2[ix].mean())), 3) for ix in np.array_split(np.arange(len(o2)), parts)])
