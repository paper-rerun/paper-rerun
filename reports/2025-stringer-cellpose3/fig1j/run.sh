#!/bin/bash
# Two jobs at a time, 4 threads each, CPU only
cd /mnt/e/Ciencia/artigos/2025-stringer-cellpose3
source .venv/bin/activate
export CUDA_VISIBLE_DEVICES= MPLBACKEND=Agg OMP_NUM_THREADS=4 MKL_NUM_THREADS=4 NUMBA_NUM_THREADS=4
for m in denoise_rec_cyto2 denoise_seg_cyto2; do
	[ -f ~/.cellpose/models/$m ] || curl -sfL -o ~/.cellpose/models/$m https://www.cellpose.org/models/$m
done
(cd ~/.cellpose/models; sha256sum cyto2torch_0 denoise_cyto2 denoise_rec_cyto2 denoise_seg_cyto2) > fig1j/models.sha256
printf '%s\n' noisy_file noisy perseg rec seg | nice -n 19 xargs -P 2 -I{} sh -c 'python fig1j/03_recount.py {} > fig1j/{}.log 2>&1; echo "EXIT $?" >> fig1j/{}.log'
