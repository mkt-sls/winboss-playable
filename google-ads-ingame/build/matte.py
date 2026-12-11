"""Rebuild a 2x transparent PNG: alpha from the 1x transparent render (upscaled),
colour from the 2x render that Figma flattened onto a known solid background."""
import sys
import numpy as np
from PIL import Image
one, two, bg, out = sys.argv[1], sys.argv[2], tuple(int(v) for v in sys.argv[3].split(',')), sys.argv[4]
C = np.asarray(Image.open(two).convert('RGB')).astype(np.float32)
h, w = C.shape[:2]
a = np.asarray(Image.open(one).convert('RGBA').resize((w, h), Image.LANCZOS)).astype(np.float32)[..., 3:4] / 255.0
B = np.array(bg, np.float32).reshape(1, 1, 3)
F = (C - (1 - a) * B) / np.maximum(a, 1e-3)
F = np.clip(F, 0, 255)
rgba = np.concatenate([F, a * 255], axis=2).round().astype(np.uint8)
Image.fromarray(rgba, 'RGBA').save(out, optimize=True)
print(out, w, h)
