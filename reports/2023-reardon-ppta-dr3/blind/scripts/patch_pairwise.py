import sys
p = sys.argv[1]
s = open(p, encoding="utf8").read()
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a)
    s = s.replace(a, b)
rep('''    w = d / d.sum()
    k = np.arange(K + 1)[:, None]
    return (np.cos(k * np.pi * (g[None, :] + 1) / 2) * w[None, :]).sum(1)
''', '''    # Least-squares cosine fit at interior points. A plain sum has an O(dy) edge error that deconvolution magnifies.
    ok = (np.abs(g) < 1) & (d > 0)
    kk = np.arange(21)
    B = np.cos(kk[None, :] * np.pi * (g[ok][:, None] + 1) / 2)
    a = np.linalg.lstsq(B, d[ok], rcond=None)[0]
    return (a / (2 * a[0]))[:K + 1] * np.where(np.arange(K + 1) == 0, 2, 1)
''')
rep('''            mu, sd, raw, x.std(), kd, half68(q, cdf), dens_sd(q, cdf)))
''', '''            mu, sd, raw, x.std(), kd, half68(q, cdf), dens_sd(q, cdf)))
        assert abs(half68(q, cdf) - raw) < 0.02 and abs(dens_sd(q, cdf) - x.std()) < 0.01
''')
rep("            mine = T[1:]\n", "            mine = T[1:10000]   # the script's loop: skies 0..9999, with sky 0 not stored\n")
rep("            p_all = float((T > ts).mean())\n", "            p_all = float((T[:10000] > ts).mean())\n            p_10001 = float((T > ts).mean())\n")
rep("p_all_10000=p_all,", "p_all_10000=p_all, p_all_10001=p_10001,")
rep('''    v = M[iu]
''', '''    v = M[iu]
    if v.size == 0:
        continue
''')
rep('''print("\n== scramble independence''', '''print("\n== stored orfs / matchs against mine")
print("orfs: max |stored - mine| = %.3g" % np.abs(scr["orfs"] - Gs).max())
ms = scr["matchs"]
print("matchs: min %.4f max %.4f mean %.4f first five %s" % (ms.min(), ms.max(), ms.mean(), np.round(ms[:5], 4).tolist()))
print("\n== scramble independence''')
rep('''            if kern == "gaussian":
                perpsr[kind, bw] =''', '''            if True:
                perpsr[kind, bw, kern] =''')
s = s.replace('perpsr["varied", "0.274"]', 'perpsr["varied", "0.274", "gaussian"]').replace('perpsr["fixed", "0.274"]', 'perpsr["fixed", "0.274", "gaussian"]')
s = s.replace('perpsr["varied", "silverman"]', 'perpsr["varied", "silverman", "gaussian"]').replace('perpsr["fixed", "silverman"]', 'perpsr["fixed", "silverman", "gaussian"]')
rep('''OUT["perpsr"] =''', '''for kern in ("gaussian", "epa"):
    for bw in ("0.274", "silverman"):
        dd = np.abs(np.array(perpsr["varied", bw, kern]) - np.array(perpsr["fixed", bw, kern]))
        oo = np.argsort(-dd)
        print("  largest |varied - fixed| %-8s %-9s: %s ; J1744-1134 rank %d of 30" % (
            kern, bw, [(PSRS[a], round(float(dd[a]), 3)) for a in oo[:3]], list(oo).index(PSRS.index("J1744-1134")) + 1))
OUT["perpsr"] =''')
open(p, "w", encoding="utf8", newline="\n").write(s)
