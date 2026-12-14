"""Dump text layer of the paper and render pages to PNG."""
import sys
import fitz

pdf, outdir = sys.argv[1], sys.argv[2]
doc = fitz.open(pdf)
with open(outdir + "/paper_text.txt", "w", encoding="utf-8") as fh:
    for i, page in enumerate(doc):
        fh.write("\n\n===== PAGE %d =====\n" % (i + 1))
        fh.write(page.get_text())
print("pages", len(doc))
if len(sys.argv) > 3:
    for p in sys.argv[3].split(","):
        page = doc[int(p) - 1]
        zoom = float(sys.argv[4]) if len(sys.argv) > 4 else 2.0
        pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom))
        pix.save(outdir + "/page%02d.png" % int(p))
