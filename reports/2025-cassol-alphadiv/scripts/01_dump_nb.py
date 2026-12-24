import json, io, sys
for nb in ["figuras.ipynb", "review.ipynb"]:
    d = json.load(io.open("repo/" + nb, encoding="utf-8"))
    out = io.open("results/nb_" + nb.replace(".ipynb", "") + ".txt", "w", encoding="utf-8", newline="\n")
    for i, c in enumerate(d["cells"]):
        src = "".join(c["source"])
        out.write("\n===== cell %d (%s) =====\n%s\n" % (i, c["cell_type"], src))
        for o in c.get("outputs", []):
            if "text" in o:
                out.write("--- out:\n" + "".join(o["text"])[:4000] + "\n")
            dat = o.get("data", {})
            for k in ("text/plain",):
                if k in dat:
                    out.write("--- out(%s):\n" % k + "".join(dat[k])[:4000] + "\n")
            if "image/png" in dat:
                out.write("--- [image/png %d bytes]\n" % len(dat["image/png"]))
    out.close()
    print(nb, len(d["cells"]), "cells")
