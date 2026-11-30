"""Syntax-check the authors' scripts without running them (ast only). stdlib."""
import sys, glob, os
for p in sorted(glob.glob(os.path.join(sys.argv[1], "**", "*.py"), recursive=True)):
    try: compile(open(p, encoding="utf8").read(), os.path.basename(p), "exec", dont_inherit=True); r = "ok"
    except Exception as e: r = "%s: %s" % (type(e).__name__, e)
    print(os.path.basename(p), "->", r)
