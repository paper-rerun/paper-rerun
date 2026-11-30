"""Download pinned repo files (paths matching a regex) and verify git blob hashes. stdlib only."""
import sys, re, json, hashlib, os, urllib.request, urllib.parse, time
from concurrent.futures import ThreadPoolExecutor
SHA = "fdbe6eb1c86d4c6cf2f1f518711e44ad1a9fd3fa"
ROOT, pat = sys.argv[1], re.compile(sys.argv[2])
tree = json.load(open(os.path.join(ROOT, "dl/meta/tree.json")))["tree"]
todo = [t for t in tree if t["type"] == "blob" and pat.search(t["path"])]
def blob(b): return hashlib.sha1(b"blob %d\0" % len(b) + b).hexdigest()
def get(t):
    out = os.path.join(ROOT, "dl/repo", t["path"])
    if os.path.exists(out) and blob(open(out, "rb").read()) == t["sha"]: return "have", t["path"]
    u = "https://raw.githubusercontent.com/danielreardon/PPTA-DR3/%s/%s" % (SHA, urllib.parse.quote(t["path"]))
    for k in range(4):
        try:
            b = urllib.request.urlopen(u, timeout=120).read(); break
        except Exception as e:
            err = e; time.sleep(3 * (k + 1))
    else: return "FAIL %r" % err, t["path"]
    if blob(b) != t["sha"]: return "HASHBAD", t["path"]
    os.makedirs(os.path.dirname(out), exist_ok=True); open(out, "wb").write(b)
    return "ok", t["path"]
with ThreadPoolExecutor(2) as ex: res = list(ex.map(get, todo))
from collections import Counter
print(len(todo), sum(t["size"] for t in todo), Counter(r[0] for r in res))
for r in res:
    if r[0] not in ("ok", "have"): print(r)
