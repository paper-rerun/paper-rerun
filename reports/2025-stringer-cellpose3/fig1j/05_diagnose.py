# Post hoc, after the score: cell counts behind the image 2 miss in rec
from pathlib import Path
import numpy as np, torch
torch.set_num_threads(4)
from cellpose import models, denoise, metrics
d = np.load("fig1j/plain.npz")
true = [d["masks_true_02"].squeeze()]
diam = d["diam_test"][2:3]
seg = models.CellposeModel(gpu=False, model_type="cyto2")
def show(name, m):
	ap, tp, fp, fn = metrics.average_precision(true, [m.squeeze()], threshold=[0.5])
	print(name, "tp fp fn", tp[0,0], fp[0,0], fn[0,0], "ap", round(float(ap[0,0]), 4), "| ap with one cell fewer or more:", [round(float(a), 4) for a in (tp[0,0]/(tp[0,0]+fp[0,0]+fn[0,0]-1), (tp[0,0]+1)/(tp[0,0]+fp[0,0]+fn[0,0]-1), (tp[0,0]+1)/(tp[0,0]+fp[0,0]+fn[0,0]))])
show("noisy, authors' masks", d["masks_noisy_02"])
x = d["test_noisy_02"][0]
show("noisy, our rerun", seg.eval([x[..., None]], channels=[1, 0], diameter=diam, channel_axis=-1, normalize=True)[0][0])
dn = denoise.DenoiseModel(gpu=False, nchan=1, diam_mean=30, pretrained_model=str(Path.home() / ".cellpose/models/denoise_rec_cyto2"))
dn.pretrained_model = "test"
im = dn.eval([x], diameter=diam, channel_axis=0)
show("rec", seg.eval(im, channels=[1, 0], diameter=diam, channel_axis=-1, normalize=True)[0][0])
