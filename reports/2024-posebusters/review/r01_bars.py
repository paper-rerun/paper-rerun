# Reads every bar rectangle of Fig. 1, 4, 5 and S4 from the PDF vector layer and turns its height into a percent
# Independent of the text layer: the label mapping can then be checked against the bars themselves
import json
import sys
from pathlib import Path

import fitz

ROOT = Path(__file__).resolve().parent.parent
doc = fitz.open(ROOT / 'paper' / 'p.pdf')


def bars_on(page_number, x_min, x_max, y_max):
	page = doc[page_number - 1]
	found = []
	for drawing in page.get_drawings():
		rect = drawing['rect']
		if rect.x0 < x_min or rect.x1 > x_max or rect.y1 > y_max + 1.0 or rect.y1 < y_max - 1.0:
			continue
		if rect.width < 3 or rect.width > 20:
			continue
		fill = drawing.get('fill')
		found.append({'x0': round(rect.x0, 1), 'x1': round(rect.x1, 1), 'top': rect.y0, 'bottom': rect.y1,
			'solid': fill is not None, 'fill': None if fill is None else [round(v, 3) for v in fill]})
	return found


out = {}
# Axis: the y of the 0% and 100% gridlines of the vector layer (page 6 and 8: 183.564 and 56.782)
for name, page_number, x_min, x_max, zero_y, hundred_y in (
		('fig1_left', 6, 60, 300, 183.564, 56.782),
		('fig4', 8, 60, 300, 183.564, 56.782),
		('fig5', 8, 330, 575, 183.564, 56.782)):
	bars = bars_on(page_number, x_min, x_max, zero_y)
	for bar in bars:
		bar['percent'] = round(100.0 * (zero_y - bar['top']) / (zero_y - hundred_y), 2)
	bars.sort(key=lambda bar: (bar['x0'], bar['solid']))
	out[name] = bars

# S4 sits on page 19 at another scale: find its baseline from the bars themselves
page = doc[18]
candidates = [d['rect'] for d in page.get_drawings() if 3 < d['rect'].width < 20 and d['rect'].height > 0]
bottoms = {}
for rect in candidates:
	bottoms[round(rect.y1, 0)] = bottoms.get(round(rect.y1, 0), 0) + 1
baseline = max(bottoms, key=bottoms.get)
words = [w for w in page.get_text('words') if w[4] in ('0%', '100%') and w[0] < 200]
zero_word = [w for w in words if w[4] == '0%'][0]
hundred_word = [w for w in words if w[4] == '100%'][0]
zero_y = (zero_word[1] + zero_word[3]) / 2.0
hundred_y = (hundred_word[1] + hundred_word[3]) / 2.0
# Correct the tick centre to the baseline offset seen on page 6/8 (label centre 183.35 vs baseline 183.6)
# Gridlines of page 19: 0% at 252.855, 100% at 94.685
scale_zero = 252.855
scale_hundred = 94.685
s4 = []
for drawing in page.get_drawings():
	rect = drawing['rect']
	if not (3 < rect.width < 20) or abs(rect.y1 - baseline) > 1.0:
		continue
	fill = drawing.get('fill')
	s4.append({'x0': round(rect.x0, 1), 'x1': round(rect.x1, 1), 'solid': fill is not None,
		'fill': None if fill is None else [round(v, 3) for v in fill],
		'percent': round(100.0 * (scale_zero - rect.y0) / (scale_zero - scale_hundred), 2)})
s4.sort(key=lambda bar: (bar['x0'], bar['solid']))
out['figS4'] = s4
out['figS4_axis'] = {'baseline': baseline, 'zero_label_centre': zero_y, 'hundred_label_centre': hundred_y}

(Path(__file__).resolve().parent / 'r01_bars.json').write_text(json.dumps(out, indent=1), encoding='utf-8')
for name, bars in out.items():
	if not isinstance(bars, list):
		print(name, bars)
		continue
	print(name, len(bars))
	for bar in bars:
		print('  ', bar['x0'], 'solid' if bar['solid'] else 'stripe', bar['fill'], bar['percent'])
sys.stdout.flush()
