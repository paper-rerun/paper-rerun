# Issue #4 and #10 on their repo say np.int32 overflows on hashes above 2^31.
# Ours ran on Linux and worked, so check what numpy 1.26.4 actually does here.
import sys
sys.path.insert(0, "/mnt/e/Ciencia/noturno/2022-probst-drfp/repo-m/src")
import numpy as np
import drfp

print("numpy", np.__version__)
try:
    print("direct:", np.array([2325499645], dtype=np.int32))
except Exception as e:
    print("direct raises:", type(e).__name__, e)

shingles = [b"CCO", b"c1ccccc1", b"CC(=O)O"]
raw = [int(__import__("hashlib").blake2b(t, digest_size=4).hexdigest(), 16) for t in shingles]
print("raw hashes:", raw)
print("hash():", drfp.DrfpEncoder.hash(shingles))

fp = drfp.DrfpEncoder.encode(
    ["CO.O[C@@H]1CCNC1.[C-]#[N+]CC(=O)OC>>[C-]#[N+]CC(=O)N1CC[C@@H](O)C1"],
    n_folded_length=2048,
)
print("encode ok, bits set:", int(fp[0].sum()))
