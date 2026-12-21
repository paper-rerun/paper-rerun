# Copies the arrays out of test_poisson.npz by walking the pickle opcodes, so nothing from the file is executed
import sys, zipfile, pickletools, hashlib
import numpy as np
SRC = "data/test_poisson_npz/test_poisson.npz"
assert hashlib.sha256(open(SRC, "rb").read()).hexdigest() == "4d60000da8bad2266faf250dd43f378d2c14975b905302d05ab8e45930772f87"
KEYS = {"test_data", "test_noisy", "masks_true", "masks_orig", "masks_noisy", "noise_levels", "diam_test", "flows_true"}
f = zipfile.ZipFile(SRC).open("arr_0.npy")
major = f.read(8)[6]
f.read(int.from_bytes(f.read(2 if major == 1 else 4), "little"))
raw = {}; shapes = {}; ints = []; tup = None; key = None
for op, arg, pos in pickletools.genops(f):
	if isinstance(arg, str) and arg in KEYS:
		key = arg; raw[key] = []; shapes[key] = []
	if op.name in ("BININT", "BININT1", "BININT2"):
		ints.append(arg)
	elif op.name.startswith("TUPLE"):
		tup = tuple(ints[-3:]); ints = []
	elif op.name == "BINBYTES" and key and len(arg) > 3:
		# In an ndarray state the flag right before the bytes says if it is Fortran order
		assert previous == "NEWFALSE", "Fortran order array, not handled"
		raw[key].append(arg); shapes[key].append(tup)
	if "PUT" not in op.name:
		previous = op.name
out = {}
for i in range(68):
	n = len(raw["test_noisy"][i]) // 4
	# Repeated shapes are memoized in the pickle, so take the first explicit one that fits the size
	shape = next(s for k in ("test_noisy", "test_data", "masks_true", "masks_noisy") for s in shapes[k][i:i + 1] if len(s) == 3 and s[0] == 1 and s[1] * s[2] == n)
	for k, t in (("test_data", "<f4"), ("test_noisy", "<f4"), ("masks_true", "<i8"), ("masks_noisy", "<u2"), ("masks_orig", "<u2")):
		out[f"{k}_{i:02d}"] = np.frombuffer(raw[k][i], t).reshape(shape)
out["diam_test"] = np.frombuffer(raw["diam_test"][0], "<f8")
out["noise_levels"] = np.frombuffer(raw["noise_levels"][0], "<f8")
np.savez("fig1j/plain.npz", **out)
print("images", 68, "shapes", sorted({out[f"test_noisy_{i:02d}"].shape for i in range(68)}))
