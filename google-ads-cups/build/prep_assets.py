"""Prepare the cups playable assets from Figma renders kept in _src/cups (gitignored).

Run: python -I google-ads-cups/build/prep_assets.py </dev/null
Sources (Figma file WB, page 46:3434 "AlbaNeagra"):
  bg_desk_nocups.png   46:3505 bg Default, 1920x1080, cups hidden (detached copy on a temp page)
  bg_mob_nocups_2x.png 46:3562 bg Default mobile at 2x (750x1248), cups hidden
  cup_t.png            46:3617 cup (desktop), 432x431, transparent
  ball200_t.png        46:3545 ball with its DM Sans text set to 200, 3x (390x390)
  cup_body_raw.png     46:3619 cup image fill (1024x1024), alpha source for removing the baked shadow
  logo_mob_2x.png      46:3459 mobile logo, rendered by render_logo_mob.py
  offer_v6_2x.png      41:498 pop-up offer "Txt V6" (Offers page), rendered by render_offer_v6.py
  offer200_2x.png      46:3473 pop-up offer at 2x, "500" redrawn as "200" by compose_offer.py
Logo, license and Montserrat come from the InGame build (google-ads/build/assets).
"""
import os, shutil
from PIL import Image
from fontTools import subset

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
SRC = os.path.join(ROOT, '_src', 'cups')
OUT = os.path.join(HERE, 'assets')
ING = os.path.join(ROOT, 'google-ads', 'build', 'assets')
os.makedirs(OUT, exist_ok=True)

def jpg(src, dst, q):
    Image.open(os.path.join(SRC, src)).convert('RGB').save(os.path.join(OUT, dst), 'JPEG', quality=q, optimize=True, progressive=True)

def png(src, dst, size=None):
    im = Image.open(os.path.join(SRC, src)).convert('RGBA')
    if size: im = im.resize(size, Image.LANCZOS)
    im.save(os.path.join(OUT, dst), 'PNG', optimize=True)

jpg('bg_desk_nocups.png', 'bg_land.jpg', 80)
jpg('bg_mob_nocups_2x.png', 'bg_port.jpg', 82)
# cup without its "chadow under cup": in Figma that ellipse is black with blend mode saturation, so on
# the scene it only desaturates the platform; a transparent export flattens it to a black ring instead.
# The template draws it as its own element (mix-blend-mode:saturation). The shadow is pure black, so the
# premultiplied colour of the export is the cup's alone: colour = premult / cup alpha, alpha = raw cup alpha.
import numpy as np
cup = np.asarray(Image.open(os.path.join(SRC, 'cup_t.png')).convert('RGBA')).astype(np.float32)
body = np.asarray(Image.open(os.path.join(SRC, 'cup_body_raw.png')).convert('RGBA')
                  .resize((432, 432), Image.LANCZOS).crop((0, 0, 432, 431))).astype(np.float32)
ab = body[..., 3:4]
rgb = np.where(ab > 0, cup[..., :3] * (cup[..., 3:4] / 255) / np.maximum(ab, 1) * 255, 0)
Image.fromarray(np.dstack([rgb.clip(0, 255), ab]).round().astype(np.uint8), 'RGBA').save(os.path.join(OUT, 'cup.png'), 'PNG', optimize=True)
png('logo_mob_2x.png', 'logo_mob.png')
png('ball200_t.png', 'ball.png', (260, 260))
png('offer_v6_2x.png', 'offer.png')  # Txt V6 (41:498), rendered by render_offer_v6.py
for n in ('logo.png', 'license.png'):
    shutil.copy(os.path.join(ING, n), os.path.join(OUT, n))

FONTS = os.path.join(os.environ['LOCALAPPDATA'], 'Microsoft', 'Windows', 'Fonts')
TEXT = 'ALEGE UN PAHAR ȘI VEZI CE AI CÂȘTIGAT Alege paharul câștigător! AMESTECĂ REVENDICĂ BONUSUL Amestecă Revendică bonusul'
def sub(src, dst):
    opts = subset.Options(); opts.flavor = 'woff2'; opts.layout_features = ['kern', 'liga']
    f = subset.load_font(os.path.join(FONTS, src), opts)
    s = subset.Subsetter(opts); s.populate(text=TEXT + TEXT.upper() + TEXT.lower()); s.subset(f)
    subset.save_font(f, os.path.join(OUT, dst), opts)
sub('Spectral-ExtraBold.ttf', 'S800.woff2')
sub('Spectral-SemiBold.ttf', 'S600.woff2')
sub('Montserrat-Black.ttf', 'M900.woff2')
total = 0
for n in sorted(os.listdir(OUT)):
    s = os.path.getsize(os.path.join(OUT, n)); total += s
    print(f'{n:16} {s:8}')
print('total', total)
