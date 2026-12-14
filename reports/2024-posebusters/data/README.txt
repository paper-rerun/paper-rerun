What is here, and what is not.

Nothing from the authors or the publisher is redistributed. The results data is CC BY 4.0, so we could
have copied it, but we keep the same rule across every report: get it from the source.

Results: Zenodo record 8278563, CC BY 4.0, https://zenodo.org/records/8278563
  posebusters_paper_results.csv
    1,298,703 bytes
    md5    a7cbe725e86e412fdfeb3c3e35c566dd  (published by Zenodo; we checked it)
    sha256 613f941c5f9beca14497acb16d6bb601ddd4e7aa94aafed8852b48038ea11efb  (recorded by us)
  posebusters_paper_data.zip, the input structures, 53,660,397 bytes
    md5 f004ac7c4e68317b5348497d2bb6bee6  (published by Zenodo; we checked it)
    Only scripts/04_cofactors.py needs this one, and it reads the zip without extracting it.

The 308 benchmark cases: the paper uses 308 cases and the CSV holds 428. The list of the 308 is not in
the Zenodo record. It is a file the first author attached to a reply on issue #31 of the code repository:
  https://github.com/maabuu/posebusters/files/14516485/posebusters_pdb_ccd_ids.txt
  2,772 bytes
  sha256 a69a7b6b9a5a52531933078ef983e6c069e3a987a1d7a733bd7d72cbe1793de6  (recorded by us; the authors
  publish no checksum for it)
Our first question to the authors is whether this list can go into the Zenodo record instead.

Code: https://github.com/maabuu/posebusters, MIT. We read it to learn how the tests are defined and to
date the flatness module. We did not run it.

Paper: arXiv 2308.05777v3, https://arxiv.org/abs/2308.05777 — the published version is Chemical Science
15, 3130 (2024), doi:10.1039/d3sc04185a. We read the bar labels from the PDF text layer and from renders
of the figures. Neither the PDF nor the renders are here.

To reproduce: put posebusters_paper_results.csv and the ids file (renamed
posebusters_pdb_ccd_ids_308.txt) in this folder, and the zip in data/zip/. scripts/02_recount.py checks
the CSV md5 before it scores anything.
