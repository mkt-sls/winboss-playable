"""Redraw the pop-up offer with 200 instead of 500.

Figma cannot edit the 500 (Gotham Pro is not installed in Figma), so: take the 2x transparent
render of 46:3473 (offer500_2x_t.png), measure the 500 ink, draw 200 with the local Gotham Pro Bold
at the same size and top, colour it with the 500 row-by-row gradient, keep ROTIRI + FĂRĂ DEPUNERE
and the header as rendered by Figma.

  python -I google-ads-cups/build/compose_offer.py _src/cups/offer500_2x_t.png _src/cups/offer200_2x.png </dev/null
"""
import sys, numpy as np
from PIL import Image, ImageFont, ImageDraw
src = Image.open(sys.argv[1]).convert('RGBA'); A = np.asarray(src).astype(np.float32)
FONT = 'C:/Users/grosu.b/AppData/Local/Microsoft/Windows/Fonts/gothampro_bold.ttf'
f = ImageFont.truetype(FONT, 293.74)
# region of the 500 in figma render: columns 0..615
reg = A[:, :615, 3].copy(); reg[:100] = 0
ys, xs = np.nonzero(reg > 128)
fy0, fy1, fx0, fx1 = ys.min(), ys.max(), xs.min(), xs.max()
def mask(txt):
    im = Image.new('L', (900, 600), 0); d = ImageDraw.Draw(im); d.text((100, 100), txt, font=f, fill=255)
    m = np.asarray(im); yy, xx = np.nonzero(m > 128); return im, yy.min(), yy.max(), xx.min(), xx.max()
m5, y0, y1, x0, x1 = mask('500')
print('figma 500 bbox', fx0, fy0, fx1, fy1, ' pil', x0, y0, x1, y1, 'size', fx1-fx0, x1-x0, fy1-fy0, y1-y0)
dx, dy = fx0 - x0, fy0 - y0  # shift pil canvas -> figma coordinates
# vertical colour profile from figma 500 (premultiplied-average where alpha high)
prof = np.zeros((A.shape[0], 3), np.float32); have = np.zeros(A.shape[0], bool)
for y in range(A.shape[0]):
    row = A[y, :615]; sel = row[:, 3] > 250
    if y < 100: sel[:] = False
    if sel.sum() > 3: prof[y] = row[sel, :3].mean(0); have[y] = True
idx = np.nonzero(have)[0]
for y in range(A.shape[0]):
    if not have[y]: prof[y] = prof[idx[np.abs(idx - y).argmin()]]
m2, a0, a1, b0, b1 = mask('200')
M2 = np.asarray(m2).astype(np.float32) / 255
W2 = b1 - b0  # ink width of 200
# rotiri block = figma columns 628.. (ROTIRI + FĂRĂ DEPUNERE), keep its own x offset to the 500 ink
rot = A[:, 615:, :]; rx = np.nonzero(rot[..., 3].max(0) > 0)[0]; rot = rot[:, rx.min():rx.max() + 1]
gap = (615 + rx.min()) - fx1  # ink gap between 500 and ROTIRI in figma
# header (AI CÂȘTIGAT) rows 0..90
hdr = A[:95]; hx = np.nonzero(hdr[..., 3].max(0) > 0)[0]
total = W2 + gap + rot.shape[1]
H = A.shape[0]; out = np.zeros((H, max(total, 1164) + 20, 4), np.float32)
OW = out.shape[1]; left = (OW - total) // 2
# paste 200 using pil mask shifted so its ink top matches figma 500 ink top
for y in range(H):
    py = y - fy0 + a0
    if 0 <= py < M2.shape[0]:
        row = M2[py, b0:b1 + 1]
        out[y, left:left + W2 + 1, :3] = prof[y]; out[y, left:left + W2 + 1, 3] = row * 255
r0 = left + W2 + gap
out[:, r0:r0 + rot.shape[1]] = np.where(rot[..., 3:4] > 0, rot, out[:, r0:r0 + rot.shape[1]])
hw = hx.max() - hx.min() + 1; h0 = (OW - hw) // 2
out[:95, h0:h0 + hw] = hdr[:, hx.min():hx.max() + 1]
img = Image.fromarray(out.round().clip(0, 255).astype(np.uint8), 'RGBA')
img = img.crop(img.getbbox()); img.save(sys.argv[2], optimize=True); print('saved', img.size)
