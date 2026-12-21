# Post hoc: locates the Fig. 1j axis ticks, then re-reads the segmentation loss line around IoU 0.8
import cv2
a = cv2.imread("paper_text/Fig1_HTML.png").astype(int)
dark = a.sum(2) < 250
print("x ticks", [x for x in range(1825, 2140) if dark[1452:1456, x].all()])
print("y ticks", [y for y in range(920, 1460) if dark[y, 1830:1834].all()])
for x in range(2004, 2018):
	col = a[1180:1290, x]
	b, g, r = col[:, 0], col[:, 1], col[:, 2]
	blue = [1180 + i for i in range(110) if b[i] > 150 and b[i] - g[i] > 60 and b[i] - r[i] > 100]
	green = [1180 + i for i in range(110) if g[i] > 80 and g[i] - b[i] > 50 and g[i] - r[i] > 50]
	ap = lambda p: round((1449 - (p[0] + p[-1]) / 2) / 516 * 0.7, 3) if p else None
	print(x, "blue", blue[:1] + blue[-1:], ap(blue), "green", green[:1] + green[-1:], ap(green))
