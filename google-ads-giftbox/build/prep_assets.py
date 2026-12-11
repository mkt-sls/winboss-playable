"""Prepare the GiftBox playable assets from Figma renders kept in _src/giftbox (gitignored).

Run: python -I google-ads-giftbox/build/prep_assets.py </dev/null
Sources (Figma file WB, page 61:4887 "29812 - [Winboss][LP] - LP Cadou"), all get_screenshot contentsOnly=true
renders. The 2x ones were rendered from a copy rescaled x2 on a temporary page (deleted afterwards), because
get_screenshot never renders above a node's own size:
  bg_desk_noobj.png    61:5084 BG (desktop) 1925x960, its "Object" group (table, boxes, arrows) hidden
  bg_mob_noobj_2x.png  61:5240 BG (mobile) at 2x, 750x1402, "Object" hidden
  box1_2x.png          61:5150 box 1 (3d black gift box with gold ribbon), 338x338
  table_2x.png         61:5149 the glass-top table, 1595x624
  arrow_2x.png         61:5153 arrow, 143x133
  txt_desk_2x.png      61:5045 "Alege cadoul și câștigă" + offer block (desktop) at 2x, 1154x740 incl. glow
  txt_mob_2x.png       61:5201 the same block (mobile) at 2x, 715x426 incl. glow
  pop_offer_2x.png     61:5429 pop-up container at 2x with its email form hidden and its own fill,
                       stroke and shadow removed (the template draws the card), 1120x834
  logo_2x.png          61:5006 full logo 2 (desktop header) at 2x, 598x138
Licence strip and the six Mixkit sound effects come from the cups build (google-ads-cups/build/assets).
"""
import os, shutil
from PIL import Image
from fontTools import subset

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
SRC = os.path.join(ROOT, '_src', 'giftbox')
OUT = os.path.join(HERE, 'assets')
CUPS = os.path.join(ROOT, 'google-ads-cups', 'build', 'assets')
os.makedirs(OUT, exist_ok=True)

def jpg(src, dst, q):
    Image.open(os.path.join(SRC, src)).convert('RGB').save(os.path.join(OUT, dst), 'JPEG', quality=q, optimize=True, progressive=True)

def png(src, dst, crop=None):
    im = Image.open(os.path.join(SRC, src)).convert('RGBA')
    if crop: im = im.crop(crop)
    # quantise to 256 colours with alpha: these are flat-ish renders, it keeps them small without visible banding
    im.quantize(colors=256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).save(os.path.join(OUT, dst), 'PNG', optimize=True) \
        if dst in QUANT else im.save(os.path.join(OUT, dst), 'PNG', optimize=True)

QUANT = {'arrow.png', 'logo.png'}
jpg('bg_desk_noobj.png', 'bg_land.jpg', 80)
jpg('bg_mob_noobj_2x.png', 'bg_port.jpg', 82)
png('box1_2x.png', 'box.png')
png('table_2x.png', 'table.png')
png('arrow_2x.png', 'arrow.png')
png('txt_desk_2x.png', 'txt_land.png')
png('txt_mob_2x.png', 'txt_port.png')
# keep the glow above the header and the full width; stop just under the last line (FĂRĂ DEPUNERE ends at y 734)
png('pop_offer_2x.png', 'offer.png', (0, 0, 1120, 760))
png('logo_2x.png', 'logo.png')
shutil.copy(os.path.join(CUPS, 'license.png'), os.path.join(OUT, 'license.png'))
for n in ('tap', 'knock', 'lift', 'win', 'fanfare'):
    shutil.copy(os.path.join(CUPS, f'sfx_{n}.mp3'), os.path.join(OUT, f'sfx_{n}.mp3'))

# Inter ExtraBold: the pop-up button font in Figma (submit-button 61:5451). Only the button text is live.
FONTS = 'C:/Windows/Fonts'   # Inter-ExtraBold.ttf is installed system-wide on this machine
TEXT = 'REVENDICĂ BONUSUL Revendică bonusul'
opts = subset.Options(); opts.flavor = 'woff2'; opts.layout_features = ['kern']
f = subset.load_font(os.path.join(FONTS, 'Inter-ExtraBold.ttf'), opts)
s = subset.Subsetter(opts); s.populate(text=TEXT); s.subset(f)
subset.save_font(f, os.path.join(OUT, 'I800.woff2'), opts)

total = 0
for n in sorted(os.listdir(OUT)):
    sz = os.path.getsize(os.path.join(OUT, n)); total += sz
    print(f'{n:16} {sz:8}')
print('total', total)
