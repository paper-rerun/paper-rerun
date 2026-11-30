What is here, and what is not.

Nothing from the authors or the publisher is redistributed. The authors' repository states no
licence. Their files come from:

  https://github.com/danielreardon/PPTA-DR3
  commit fdbe6eb1c86d4c6cf2f1f518711e44ad1a9fd3fa

manifest.json lists the 1,823 files we used (199.7 MB), each with its git blob hash.
scripts/02_download.py fetches them into data/repo and checks every hash. TLS verification stays on,
and no login is needed.

The paper's numbers come from the LaTeX source of arXiv:2306.16215:

  https://arxiv.org/e-print/2306.16215

Unpack it into paper/src, then run scripts/00_extract_text.py. The source also holds the vector figures
that scripts/07 to 09, the review and the blind recount read. We do not redistribute the figures or
the drawing data extracted from them. scripts/08 writes the curves that scripts/09 reads.

Outside this folder:
  - data/repo, the paper source, and the raw figure streams
  - runs/out/factor_curves.json and factor_total_points.json, made by scripts/08 and 09
  - review/fetch, which holds the scrambled skies (scrambles_02_ppta.npz, from the same commit) and
    copies of the authors' README files
  - blind/dl, the blind recount's own downloads, and its two per-pair width arrays

The .npy and .npz files are read with allow_pickle=False, so they can't run code when loaded.

scripts/00 to 09 use paths relative to this folder. The review scripts r1 to r7 have absolute paths
to the computer where they ran, so change those before running them elsewhere.
