"""Other checks in PREREG: priors (3sig json), positions vs par files, TOAs, spans, figure dashed line. Run with python -P."""
import sys, os, glob, json, re, zlib
import numpy as np

ROOT = sys.argv[1]
D = os.path.join(ROOT, "dl/repo/analysis_codes/data/all")
PSRS = re.findall(r"'(J\d{4}[+-]\d{4})'", open(os.path.join(ROOT, "dl/repo/analysis_codes/pairwise/correlations_utils_ipta.py")).read())

print("== 3-sigma prior files: red noise")
lows = []
for p in PSRS:
    lo = json.load(open(glob.glob(os.path.join(D, "noiseFiles/3sig", p + "_*p0015s.json"))[0]))
    hi = json.load(open(glob.glob(os.path.join(D, "noiseFiles/3sig", p + "_*p9985s.json"))[0]))
    k = p + "_red_noise_log10_A"
    if k in lo:
        a = lo[k] - 2
        lows.append((a, p, hi[k] + 1, lo[p + "_red_noise_gamma"], hi[p + "_red_noise_gamma"]))
for a, p, b, g1, g2 in sorted(lows, reverse=True)[:6]:
    print("  %s prior lower %.3f (clipped at -18: %.3f) upper %.3f (clipped %.3f) ; gamma p0.15 %.3f p99.85 %.3f" % (p, a, max(a, -18), b, min(b, -11), g1, g2))
print("  pulsars with unclipped lower bound >= -17:", [p for a, p, *_ in lows if a >= -17], "of", len(lows))

print("\n== positions.json vs par files")
pos = json.load(open(os.path.join(ROOT, "dl/repo/analysis_codes/pairwise/positions.json")))


def hms(s, f=1.0):
    sg = -1 if s.strip().startswith("-") else 1
    v = [abs(float(t)) for t in s.split(":")] + [0, 0]
    return sg * f * (v[0] + v[1] / 60 + v[2] / 3600)


worst = []
for p in PSRS:
    par = {}
    for l in open(glob.glob(os.path.join(D, p + "*.par"))[0], errors="replace"):
        t = l.split()
        if len(t) > 1:
            par.setdefault(t[0], t[1])
    if "RAJ" in par:
        ra, de = np.radians(hms(par["RAJ"], 15)), np.radians(hms(par["DECJ"]))
        v = np.array([np.cos(de) * np.cos(ra), np.cos(de) * np.sin(ra), np.sin(de)])
    else:
        lon = np.radians(float(par.get("ELONG", par.get("LAMBDA")))); lat = np.radians(float(par.get("ELAT", par.get("BETA"))))
        e = np.radians(84381.406 / 3600)
        x, y, z = np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)
        v = np.array([x, y * np.cos(e) - z * np.sin(e), y * np.sin(e) + z * np.cos(e)])
    worst.append((np.degrees(np.arccos(np.clip(v @ np.array(pos[p]), -1, 1))) * 3600, p))
print("  largest offset (arcsec):", sorted(worst, reverse=True)[:3])

print("\n== TOAs")
tims = {}
files = {}
for f in sorted(glob.glob(os.path.join(D, "*.tim"))):
    m = []
    for l in open(f, errors="replace"):
        t = l.split()
        if len(t) >= 5 and t[0] not in ("C", "#", "FORMAT", "MODE", "INCLUDE", "EFAC", "EQUAD", "TIME", "JUMP") and not l.startswith(("#", "C ")):
            try:
                m.append(float(t[2]))
            except ValueError:
                pass
    tims[os.path.basename(f)[:-4]] = np.array(m)
print("  tim files:", len(tims), "total TOAs (all):", sum(map(len, tims.values())), "; 30 pulsars:", sum(len(tims[p]) for p in PSRS))
a30 = np.concatenate([tims[p] for p in PSRS])
span = a30.max() - a30.min()
print("  30-pulsar MJD range %.3f - %.3f span %.2f d = %.3f yr ; span/240 = %.4f -> floor %d" % (a30.min(), a30.max(), span, span / 365.25, span / 240, span // 240))
print("  with printed 6605 d: 6605/240 = %.4f -> floor %d ; N=28 needs a span >= %d d" % (6605 / 240, 6605 // 240, 28 * 240))
for k in ("J1741+1351", "J1824-2452A"):
    if k in tims:
        print("  %s: %d TOAs, %d distinct integer MJDs, span %.0f-%.0f" % (k, len(tims[k]), len(set(tims[k].astype(int))), tims[k].min(), tims[k].max()))
for L, i in ((9, 1), (9, 10), (6, 13)):
    a = 53040 + (i - 1) * 365.2425
    b = a + L * 365.2425
    inw = [p for p in PSRS if ((tims[p] >= a) & (tims[p] <= b)).sum() > 1]
    okp = [p for p in inw if np.ptp(tims[p][(tims[p] >= a) & (tims[p] <= b)]) >= 240]
    print("  slice %dyr #%d MJD %.0f-%.0f: pulsars with >1 TOA %d ; with span >= 240 d %d" % (L, i, a, b, len(inw), len(okp)))
print("  8th harmonic: f = %.3f nHz, period %.3f yr" % (8 / (6605 * 86400) * 1e9, 6605 / 8 / 365.25))

print("\n== figure log10_A_time_uniformul2.pdf: long horizontal lines")
raw = open(os.path.join(ROOT, "dl/paper/src/log10_A_time_uniformul2.pdf"), "rb").read()
streams = []
for m in re.finditer(rb"stream\r?\n(.*?)endstream", raw, re.S):
    try:
        streams.append(zlib.decompress(m.group(1)))
    except zlib.error:
        pass
txt = max((s for s in streams if b" re" in s or b" l\n" in s), key=len, default=b"").decode("latin1")
open(os.path.join(ROOT, "runs/out/fig_slices_stream.txt"), "w").write(txt)
lines = re.findall(r"(-?[\d.]+) (-?[\d.]+) m\s+(-?[\d.]+) (-?[\d.]+) l\s+S", txt)
for x1, y1, x2, y2 in lines:
    if abs(float(y1) - float(y2)) < 1e-6 and abs(float(x2) - float(x1)) > 100:
        print("  hline y=%s x=%s..%s" % (y1, x1, x2))
print("  stream length", len(txt), "- saved for the tick positions")
