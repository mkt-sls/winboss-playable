"""Make the pop-up offer symmetric: the "200" spans exactly from the top of ROTIRI to the bottom of the
red FĂRĂ DEPUNERE label.

In Figma (46:3478) the number box is 117 tall and centred in a 133.9 row, so at 2x the 500 ink starts
18px above ROTIRI and ends 48px above the bottom of the red label; compose_offer.py copied that. The
owner asked for the two blocks to line up. The number is scaled up (premultiplied, Lanczos) instead of
shrinking the label, so the label text keeps its Figma size; the header is re-centred over the new width.

  python -I google-ads-cups/build/align_offer.py _src/cups/offer200_2x.png _src/cups/offer200_2x_aligned.png </dev/null
"""
import sys, numpy as np
from PIL import Image
A = np.asarray(Image.open(sys.argv[1]).convert('RGBA')).astype(np.float32)
H, W = A.shape[:2]; al = A[..., 3] > 128
red = (A[..., 0] > 180) & (A[..., 1] < 90) & (A[..., 2] < 90) & al
ry, rx = np.nonzero(red); lab_x0, lab_y1 = rx.min(), ry.max()
TOP = 100                                   # rows above this are the AI CÂȘTIGAT header
num = al.copy(); num[:TOP] = False; num[:, lab_x0 - 10:] = False
ny, nx = np.nonzero(num); n_y0, n_y1, n_x0, n_x1 = ny.min(), ny.max(), nx.min(), nx.max()
rot = al.copy(); rot[:TOP] = False; rot[:, :lab_x0 - 10] = False
oy, ox = np.nonzero(rot); r_y0, r_x0, r_x1 = oy.min(), ox.min(), ox.max()
gap = r_x0 - n_x1
# number, premultiplied, scaled so its ink height = ROTIRI top .. label bottom
N = A[n_y0:n_y1 + 1, n_x0:n_x1 + 1].copy(); N[..., :3] *= N[..., 3:4] / 255
th = lab_y1 - r_y0 + 1; s = th / N.shape[0]; nw = round(N.shape[1] * s)
Ns = np.dstack([np.asarray(Image.fromarray(N[..., c]).resize((nw, th), Image.LANCZOS)) for c in range(4)]).clip(0, 255)
Ns[..., :3] = np.where(Ns[..., 3:4] > 0, Ns[..., :3] / np.maximum(Ns[..., 3:4], 1e-3) * 255, 0)
R = A[TOP:, r_x0:r_x1 + 1]                  # ROTIRI + label, untouched
total = nw + gap + R.shape[1]
hdr = A[:TOP]; hx = np.nonzero(hdr[..., 3].max(0) > 0)[0]; hw = hx.max() - hx.min() + 1
OW = max(total, hw); out = np.zeros((H, OW, 4), np.float32); left = (OW - total) // 2
out[r_y0:r_y0 + th, left:left + nw] = Ns
out[TOP:, left + nw + gap:left + total] = R
h0 = (OW - hw) // 2; out[:TOP, h0:h0 + hw] = hdr[:, hx.min():hx.max() + 1]
img = Image.fromarray(out.round().clip(0, 255).astype(np.uint8), 'RGBA'); img = img.crop(img.getbbox())
img.save(sys.argv[2], optimize=True)
print(f'number {n_x1-n_x0+1}x{n_y1-n_y0+1} -> {nw}x{th} (x{s:.3f}); top {n_y0}->{r_y0}, bottom {n_y1}->{lab_y1}; size {img.size}')
