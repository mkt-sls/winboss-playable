"""Copy Figma exports from _src/fig into build/assets, resized and recompressed for the ad.

Run from anywhere: python -I google-ads-ingame/build/prep_assets.py </dev/null
Source exports (gitignored) come from Figma file WB, page 40:2 (LP) and 41:146 (Offers).
"""
import os, shutil
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.normpath(os.path.join(HERE, '..', '..', '_src', 'fig'))
# transparent renders (get_screenshot contentsOnly=true); plain exports are flattened onto the section's #444 fill
SRCT = os.path.normpath(os.path.join(HERE, '..', '..', '_src', 'figT'))
OUT = os.path.join(HERE, 'assets')
os.makedirs(OUT, exist_ok=True)

def jpg(src, dst, size=None, q=80):
    im = Image.open(os.path.join(SRC, src)).convert('RGB')
    if size: im = im.resize(size, Image.LANCZOS)
    im.save(os.path.join(OUT, dst), 'JPEG', quality=q, optimize=True, progressive=True)

def png(src, dst, size=None):
    im = Image.open(os.path.join(SRCT, src)).convert('RGBA')
    if size: im = im.resize(size, Image.LANCZOS)
    im.save(os.path.join(OUT, dst), 'PNG', optimize=True)

jpg('bg_desk.jpg', 'bg_land.jpg', (1920, 1080), 78)      # 40:55 Bg (desktop, crown + light beams included)
jpg('bg_mob.jpg', 'bg_port.jpg', (750, 1456), 80)        # 40:72 BG (mobile)
png('reel.png', 'reel.png')                               # 40:71 reel frame 933x772
png('btn.png', 'btn.png')                                 # 40:64 spin button (179 + glow = 187)
png('logo.png', 'logo.png')  # rebuilt 2x by matte.py                               # 40:747 NEW LOGO WINBOSS @2x
png('license.png', 'license.png')  # rebuilt 2x by matte.py                         # 41:233 License Winboss @2x
png('crown_deco.png', 'crown_deco.png')                   # 40:1192 crown, mobile bottom-left (305x314 incl. glow)
png('coupon.png', 'coupon.png')  # rebuilt 2x by matte.py                           # 41:450 coupon 25 RON FREEBET @2x
# symbols: d = default (40:78), w = winning (40:141)
for k in ('crown', 'boss', 'diamond', 'woman', 'cherry', 'dog'):
    png(f'd_{k}.png', f'd_{k}.png'); png(f'w_{k}.png', f'w_{k}.png')
total = 0
for n in sorted(os.listdir(OUT)):
    s = os.path.getsize(os.path.join(OUT, n)); total += s
    print(f'{n:18} {s:8}')
print('total', total)
