"""POST HOC checks on the pairwise products. Run with python -B -P."""
import sys, os, io, re, zlib, contextlib
import numpy as np

ROOT = sys.argv[1]
sys.path.insert(0, os.path.join(ROOT, "scripts"))
with contextlib.redirect_stdout(io.StringIO()):
    import pairwise as W   # re-runs the main analysis (deterministic, same outputs)

print("== stored orfs: try the other pair order")
so = W.scr["orfs"]
i2, j2 = np.triu_indices(30, 1)
alt = W.hd(np.einsum("sik,sik->si", W.X[:, i2], W.X[:, j2]))
print("  get_pairs order: max diff %.3g ; i<j row order: max diff %.3g ; per-sky sorted values: max diff %.3g" % (
    np.abs(so - W.Gs).max(), np.abs(so - alt).max(), np.abs(np.sort(so, 1) - np.sort(W.Gs, 1)).max()))
print("  matchs vs match with the real sky: max |matchs - |m0|| %.3g ; max |matchs - m0| %.3g" % (
    np.abs(W.scr["matchs"] - np.abs(W.m0)).max(), np.abs(W.scr["matchs"] - W.m0).max()))

print("\n== what is 0.274? smallest half-width and smallest std over pairs, smoothing removed")
for kind in ("fixed", "varied"):
    for K in (7, 8, 9, 10, 11):
        r = [W.deconv(g, d, 0.274, K) for g, d in W.dens[kind, "gaussian", "0.274"]]
        s = np.array([W.half68(*q) for q in r]); t = np.array([W.dens_sd(*q) for q in r])
        a, b = s.argmin(), t.argmin()
        print("  %-6s K=%-2d min s68 %.4f (%s-%s) ; min std %.4f (%s-%s)" % (
            kind, K, s[a], W.PSRS[W.IA[a]], W.PSRS[W.IB[a]], t[b], W.PSRS[W.IA[b]], W.PSRS[W.IB[b]]))

print("\n== figure factorised_psr_log10_A_p_ratios_kde_hd.pdf: does it contain vector markers we can read?")
raw = open(os.path.join(ROOT, "dl/paper/src/factorised_psr_log10_A_p_ratios_kde_hd.pdf"), "rb").read()
best = b""
for m in re.finditer(rb"stream\r?\n(.*?)\r?\nendstream", raw, re.S):
    try:
        s = zlib.decompress(m.group(1))
    except zlib.error:
        continue
    if len(s) > len(best) and b" m\n" in s:
        best = s
open(os.path.join(ROOT, "runs/out/fig_hd_stream.txt"), "wb").write(best)
print("  saved", len(best), "bytes")

print("\n== per-pulsar linear ratios for the named pulsars (varied / fixed)")
for kern in ("gaussian", "epa"):
    for bw in ("0.274", "silverman"):
        print("  %-8s %-9s" % (kern, bw), {p: (round(10 ** W.perpsr["varied", bw, kern][W.PSRS.index(p)], 2),
              round(10 ** W.perpsr["fixed", bw, kern][W.PSRS.index(p)], 2)) for p in ("J1744-1134", "J1603-7202", "J1713+0747")})
