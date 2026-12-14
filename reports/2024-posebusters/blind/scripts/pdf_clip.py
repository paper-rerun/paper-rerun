"""Render a clip of one page. Args: pdf page(1-based) x0 y0 x1 y1 (fraction of page) zoom out.png"""
import sys
import fitz

pdf, p, x0, y0, x1, y1, zoom, out = sys.argv[1:9]
page = fitz.open(pdf)[int(p) - 1]
r = page.rect
clip = fitz.Rect(r.width * float(x0), r.height * float(y0), r.width * float(x1), r.height * float(y1))
page.get_pixmap(matrix=fitz.Matrix(float(zoom), float(zoom)), clip=clip).save(out)
