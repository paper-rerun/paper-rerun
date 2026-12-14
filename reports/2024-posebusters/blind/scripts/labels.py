"""Pre-freeze look: Zenodo description, and ONLY dataset/method/post-processing labels of the CSV.
No test, RMSD, identity or cofactor values are read (those columns are never touched here)."""
import csv
import json
import sys
from collections import Counter

record, csvpath, out = sys.argv[1:4]
d = json.load(open(record, encoding="utf-8"))
with open(out, "w", encoding="utf-8") as fh:
    fh.write(d["metadata"].get("description", "") + "\n\n")
    fh.write("created %s updated %s\n\n" % (d.get("created"), d.get("updated")))
    counts = Counter()
    with open(csvpath, newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        header = next(reader)
        idx = [header.index(c) for c in ("dataset", "method", "post-processing")]
        n = 0
        for row in reader:
            n += 1
            counts[tuple(row[i] for i in idx)] += 1
    fh.write("data rows %d, header cols %d\n" % (n, len(header)))
    for k, v in sorted(counts.items()):
        fh.write("%s\t%d\n" % ("\t".join(k), v))
