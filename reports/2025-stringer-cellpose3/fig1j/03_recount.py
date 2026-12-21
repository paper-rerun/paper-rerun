# Fig. 1j on CPU: same calls and settings as seg_eval_cp3() in the authors' paper/3.0/analysis.py
# usage: 03_recount.py noisy_file | noisy | rec | seg | perseg
import sys, json, time
from pathlib import Path
import numpy as np, torch
torch.set_num_threads(4)
from cellpose import models, denoise, metrics
which = sys.argv[1]
d = np.load("fig1j/plain.npz")
noisy = [d[f"test_noisy_{i:02d}"] for i in range(68)]
true = [d[f"masks_true_{i:02d}"].squeeze() for i in range(68)]
diam = d["diam_test"]
start = time.time()
if which == "noisy_file":
	# Masks the authors stored in the file
	masks = [d[f"masks_noisy_{i:02d}"].squeeze() for i in range(68)]
else:
	seg_model = models.CellposeModel(gpu=False, model_type="cyto2")
	if which == "noisy":
		imgs = [x[0][..., None] for x in noisy]
	else:
		name = {"rec": "denoise_rec_cyto2", "seg": "denoise_seg_cyto2", "perseg": "denoise_cyto2"}[which]
		dn = denoise.DenoiseModel(gpu=False, nchan=1, diam_mean=30, pretrained_model=str(Path.home() / ".cellpose/models" / name))
		dn.pretrained_model = "test"
		imgs = dn.eval([x[0] for x in noisy], diameter=diam, channel_axis=0)
	masks = seg_model.eval(imgs, channels=[1, 0], diameter=diam, channel_axis=-1, normalize=True)[0]
	masks = [m.squeeze() for m in masks]
ap = metrics.average_precision(true, masks, threshold=np.arange(0.5, 1.05, 0.05))[0]
json.dump({"which": which, "n": len(masks), "mean": [float(x) for x in ap.mean(axis=0)], "ap50": [float(x) for x in ap[:, 0]], "seconds": time.time() - start}, open(f"fig1j/ap_{which}.json", "w"), indent=1)
print(which, np.round(ap.mean(axis=0), 4), "image 2:", round(float(ap[2, 0]), 4), f"{time.time() - start:.0f}s")
