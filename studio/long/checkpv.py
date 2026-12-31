"""Flags preview pictures that are mostly black, mostly one flat colour, or blown out. usage: python3 checkpv.py WORK/preview"""
import sys, os, cv2, numpy as np
d = sys.argv[1]; bad = []
for f in sorted(os.listdir(d)):
    im = cv2.imread(os.path.join(d, f)); g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(float)
    dark = (g < 18).mean(); hot = (g > 245).mean(); edges = cv2.Canny(im, 60, 150).mean() / 255
    why = []
    if dark > .45: why.append(f'dark {dark:.0%}')
    if hot > .2: why.append(f'blown {hot:.0%}')
    if edges < .012: why.append(f'flat {edges:.3f}')
    if why: bad.append(f[:-4]); print(f[:-4], ', '.join(why))
print('FLAGGED', len(bad), ' '.join(bad))
