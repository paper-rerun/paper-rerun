Nothing from the authors or the publisher is redistributed here. Fetch the deposit yourself:

  https://zenodo.org/records/13750664/files/janosh/matbench-discovery-v1.3.1.zip?download=1
  -> data/dl/mbd.zip
  md5     4bc4fad1d52eef72ab7356306b2b69ae
  size    122,237,365 bytes
  licence CC BY 4.0

Same content as GitHub janosh/matbench-discovery at tag v1.3.1; the folders inside the zip say c01992a.
The scripts read the zip in memory, never unpack it, and never import or run code from it.

The two rows added on 2026-12-21 need two more files, from commit 3b10be1c of the same repository:

  https://raw.githubusercontent.com/janosh/matbench-discovery/3b10be1c997f43682dba495009b77b3cc68af5ec/models/orb/orbff-mptrj-only-v2-20241014.csv.gz
  -> data/dl_later/orbff-mptrj-only-v2-20241014.csv.gz
  sha256  1353973466f48ce7e2891c931f92058d7e72c3f73274d33ca9ea32285635d386
  size    2,385,270 bytes

  https://raw.githubusercontent.com/janosh/matbench-discovery/3b10be1c997f43682dba495009b77b3cc68af5ec/models/eqV2/eqV2-s-dens-mp.csv.gz
  -> data/dl_later/eqV2-s-dens-mp.csv.gz
  sha256  6e6259c878ad7c78235394ba32c49a6e30b094ac4310a15b5660636f5f3286b8
  size    2,381,004 bytes

Do NOT substitute the main branch: its ground truth was recomputed (2026-11-19-wbm-summary) after the
paper, so the numbers will not be the published ones.

The paper (Nat. Mach. Intell. 2025) is at https://doi.org/10.1038/s42256-025-01055-1, with the correction
at https://doi.org/10.1038/s42256-025-01117-4. The preprint is arXiv 2308.14920. Neither is included here.
