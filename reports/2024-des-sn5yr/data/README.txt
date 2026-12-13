What is here, and what is not.

Nothing from the authors or the publisher is redistributed. The repository states no licence.

Chains: https://github.com/des-science/DES-SN5YR, tag 1.3, commit e3493cb3b9505fc1f3f392d887364b50dae21439,
folder 5_COSMOLOGY/chains. manifest.json lists the 24 files we used with their git blob hashes.
scripts/02_recount.py downloads them into data/chains and checks every hash before scoring. Do not use
the main branch: it was switched to the Dovekie reanalysis on 2025-11-13.

Paper: arXiv:2401.02929, LaTeX source from https://arxiv.org/e-print/2401.02929, unpacked into paper/src.

Left out on purpose: the chains, the chain headers the blind recount dumped (headers.txt, header_summary*),
the paper source, ChainConsumer's source and the virtual environment the review used.

The review scripts and the blind recount's scripts use absolute paths on the computer where they ran.
