"""Outline of the drawn cup in cup.png as a CSS polygon() in % of the box: the cups' tap area in template.html.

  python -I google-ads-cups/build/cup_hit_poly.py google-ads-cups/build/assets/cup.png </dev/null
"""
import sys
import numpy as np
from PIL import Image
A = np.array(Image.open(sys.argv[1]).convert('RGBA'))[..., 3] > 128
H, W = A.shape
ys = np.where(A.any(1))[0]
rows = list(range(ys.min(), ys.max() + 1, 12)) + [ys.max()]
L, R = [], []
for y in rows:
    xs = np.where(A[y])[0]
    L.append((xs.min(), y)); R.append((xs.max() + 1, y))
pts = L + R[::-1]
f = lambda v, n: f'{100 * v / n:.1f}%'
print('polygon(' + ','.join(f'{f(x, W)} {f(y, H)}' for x, y in pts) + ')')
