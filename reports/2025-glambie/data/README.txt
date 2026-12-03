What is here, and what is not.

Nothing from the authors or the publisher is redistributed.

Data: GlaMBIE Dataset 1.0.0, doi:10.5904/wgms-glambie-2024-07, from the World Glacier Monitoring Service:
  https://wgms.ch/downloads/GlaMBIE_Data_DOI_10.5904_wgms-glambie-2024-07.zip
  771,652 bytes, sha256 in glambie.zip.sha256 (recorded by us; WGMS publishes no checksum).
  Rights on the WGMS page: "Open access under requirement of correct citation". No login and no click-through.
  Put the zip in data/ as glambie.zip; the scripts read the CSVs straight from it.

Paper: The GlaMBIE Team, Nature 639, 382-388 (2025), doi:10.1038/s41586-024-08545-z, open access.
  scripts/01_claims.py reads paper/table1.txt, which we made from
  https://www.nature.com/articles/s41586-024-08545-z/tables/1 (rows joined with " | ").

Code consulted: https://github.com/earthwave/glambie, tag v1.0.118 (commit 7a7b2321).

Left out on purpose: the zip, the article text, the table page, the authors' code, and the blind recount's
recount.json, which repeats the global annual series, and its copies of the article text.

The scripts in review/ and blind/scripts/ use absolute paths on the computer where they ran.
