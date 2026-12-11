"""Turn the Figma renders kept in _src/scratchcard (gitignored) into build/assets/.

  python -I google-ads-scratchcard/build/prep_assets.py </dev/null

Figma file WB, page 70:7336 "32590 - [Winboss][UI/UX][Ads] - Scratch Card" (ADR-0006: renders with
get_screenshot contentsOnly, scaled copies made on a temporary page that was deleted afterwards):
  70:7422  BG desktop 1920x1080                 -> bg_land.png
  70:7691  bg mobile 375x728, copy scaled x2    -> bg_port.png (750x1456)
  70:7343  Frame 12 of "1 · scratch", hint hidden            -> card_scratch.png (856x600, the foil with the ?)
  70:7437  Frame 12 of "2 · revealed", hint + symbols hidden -> card_base.png (856x600, the card under the foil)
  70:7850/7852/7854/7856  Symbol=Bell/Cherry/Seven/Coin 200, copies x2 -> s_*.png (400x400, coin 440x440 with its shadow)
  70:7341  title "RĂZUIEȘTE ȘI CÂȘTIGĂ" (Gotham Pro, with glow) -> title.png (1160x155 for a 1116x110 node)
  70:7344  hint strip "GĂSEȘTE 3 SIMBOLURI IDENTICE ȘI IA BONUSUL!" -> hint.png (711x97)
  70:7785  pop-up "FELICITĂRI! AI CÂȘTIGAT"                -> pop_title.png
  70:7786  pop-up offer block 200 ROTIRI / FĂRĂ DEPUNERE / chip -> pop_offer.png (572x225)
The "Răzuiește automat" button is CSS with live Montserrat SemiBold (subset below), the Figma render of it
came out on grey because its glass background has nothing behind it on a blank page.
"""
import os
from pathlib import Path
from PIL import Image
from fontTools import subset

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
SRC = ROOT / '_src' / 'scratchcard'
OUT = HERE / 'assets'
OUT.mkdir(exist_ok=True)


def jpg(name, out, q=84):
    Image.open(SRC / name).convert('RGB').save(OUT / out, 'JPEG', quality=q, optimize=True, progressive=True)


def png(name, out=None, size=None, colors=None):
    im = Image.open(SRC / name).convert('RGBA')
    if size:
        im = im.resize(size, Image.LANCZOS)
    if colors:  # palette PNG keeps alpha and cuts the size; only for flat art
        im = im.quantize(colors, method=Image.FASTOCTREE)
    im.save(OUT / (out or name), optimize=True)


jpg('bg_land.png', 'bg_land.jpg')
jpg('bg_port.png', 'bg_port.jpg')
png('card_scratch.png')
png('card_base.png')
# symbols drawn at 171 px in landscape, 137 px in portrait: 256 px is enough for a 1.5x screen
for s in ('bell', 'cherry', 'seven'):
    png(f's_{s}.png', size=(256, 256))
png('s_coin.png', size=(282, 282))
png('title.png')
png('hint.png')
png('pop_title.png')
png('pop_offer.png')

# Montserrat SemiBold subset for the "Răzuiește automat" button text
ttf = Path(os.environ['LOCALAPPDATA'], 'Microsoft', 'Windows', 'Fonts', 'Montserrat-SemiBold.ttf')
if not ttf.exists():
    ttf = Path(os.environ['WINDIR'], 'Fonts', 'Montserrat-SemiBold.ttf')
opt = subset.Options(); opt.flavor = 'woff2'; opt.layout_features = ['kern', 'liga']
f = subset.load_font(str(ttf), opt)
sub = subset.Subsetter(opt); sub.populate(text='Răzuiește automat RĂZUIEȘTE AUTOMAT'); sub.subset(f)
subset.save_font(f, str(OUT / 'M600.woff2'), opt)

for p in sorted(OUT.iterdir()):
    print(f'{p.name:20} {p.stat().st_size:>9}')

# Montserrat Bold subset for the pop-up CTA (Figma: Gotham Pro Bold 36px, not embeddable, ADR-0006)
ttf = ttf.with_name('Montserrat-Bold.ttf')
f = subset.load_font(str(ttf), opt)
sub = subset.Subsetter(opt); sub.populate(text='REVENDICĂ BONUSUL Revendică bonusul'); sub.subset(f)
subset.save_font(f, str(OUT / 'M700.woff2'), opt)
print('M700.woff2', (OUT / 'M700.woff2').stat().st_size)
