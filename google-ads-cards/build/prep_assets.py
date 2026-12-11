"""Render the GameCards playable assets with Chrome from the Figma sources kept in _src/cards (gitignored).

  python -I google-ads-cards/build/prep_assets.py </dev/null  ->  google-ads-cards/build/assets/

Figma file WB, page 63:5976 "19439 - [Winboss][LP] - GameCards":
  67:6091  desktop 1920x1080      67:6167  mobile 375x640 (rendered at 2x = 750x1280)
  67:5981  card symbols 150x200: Default (back), Variant2 (gold), Variant3..6 (dark 200/100/50/5)
  67:6138  pop-up (title "Felicitări! Ai câștigat", line, glow 408597416_11571034)
Sources in _src/cards: bg1.png (enhanced_fcf07e7a, 4096x2304), bg2.png (enhanced_9b0e9a3c, 2752x1536),
cardback.jpg (108934), diamond_big.svg, orn_gold.svg, orn_dark.svg, glow.png. The Figma logo (01a_logo) is not used:
the ad takes the WinBoss logo of the other ads.

Every layer below is the Figma node's own CSS. The card text is Gotham Pro Black (local font, not embedded),
so cards and titles are images. gothampro_* has no Ă, Ș or Ț: those glyphs fall back to Gotham-Bold/Black.
Brief: the gold card says 200 ROTIRI GRATUITE (Figma: 500 ROTIRI GRATIS). GRATUITE is longer than GRATIS, so
its size is fitted to the width of ROTIRI above it; the dark cards use GRATUITE too, so every card reads alike.
"""
import os, shutil
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
SRC = ROOT / '_src' / 'cards'
OUT = HERE / 'assets'
CUPS = ROOT / 'google-ads-cups' / 'build' / 'assets'
TMP = ROOT / 'out' / 'cards'
OUT.mkdir(exist_ok=True); TMP.mkdir(parents=True, exist_ok=True)
F = Path(os.environ['LOCALAPPDATA'], 'Microsoft', 'Windows', 'Fonts').as_uri() + '/'
s = lambda n: (SRC / n).as_uri()

FONTS = f'''@font-face{{font-family:GP;font-weight:700;src:url({F}gothampro_bold.ttf)}}
@font-face{{font-family:GP;font-weight:900;src:url({F}gothampro_black.ttf)}}
@font-face{{font-family:GB;font-weight:700;src:url({F}Gotham-Bold.otf)}}
@font-face{{font-family:GB;font-weight:900;src:url({F}Gotham-Black.otf)}}
html,body{{margin:0;background:transparent}}'''

# ---------- cards (Frame 6 symbols, 150x200, rendered at 2x) ----------
CARD_CSS = f'''
.c{{position:relative;width:150px;height:200px;border-radius:16px;overflow:hidden;background:#000;box-sizing:border-box;border:.3px solid #fdd782}}
.c.g{{border-color:#feffc0}}
.tex{{position:absolute;left:-.3px;top:-.3px;width:150px;height:200px;display:flex;align-items:center;justify-content:center}}
.tex i{{display:block;flex:none;width:200px;height:150px;transform:rotate(-90deg);background:url({s('cardback.jpg')}) center/cover}}
.g .tex i{{background:linear-gradient(-45deg,#fbf0b3 17.365%,#cca159 49.686%,#e2a655 82.635%)}}
.dia{{position:absolute;left:31.7px;top:32.7px;width:87px;height:134.088px}}
.dia img{{position:absolute;left:0;top:0;width:100%;height:102.98%}}
.b1,.b2,.in{{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);box-sizing:border-box}}
.b1{{width:130px;height:180px;border:1px solid #feffc0;border-radius:12px}}
.b2{{width:120px;height:170px;border:.5px solid #feffc0;border-radius:8px}}
.in{{width:130px;height:180px;overflow:hidden}}
.d .in{{border:.5px solid #feffc0;border-radius:8px}}
.g .in{{border:1px solid #000;border-radius:12px;box-shadow:1px 1px 0 #ffffff80,-1px -1px 0 #ffffff80}}
.t{{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);display:flex;flex-direction:column;align-items:center;
font-family:GP,GB;font-weight:900;text-transform:uppercase;white-space:nowrap;text-align:center;text-box:trim-both cap alphabetic}}
.t p{{margin:0}}
.t .n{{font-size:46px;line-height:30px}} .t .r{{font-size:28px;line-height:34px}} .t .w{{line-height:26px}}
.g .t p{{color:#b02414;text-shadow:0 1.5px 0 #fffad0,.5px .5px 0 #630504}}
.d .t p{{background:linear-gradient(203.94deg,#feffc0 23.187%,#fdd782 76.32%);-webkit-background-clip:text;background-clip:text;color:transparent;
-webkit-text-fill-color:transparent;filter:drop-shadow(0 1px 0 #a69f5e);padding:.12em 0;margin:-.12em 0}}
.orn{{position:absolute;left:calc(50% - .21px);transform:translateX(-50%);display:flex;align-items:center;gap:6px}}
.orn.top{{top:19.7px}} .orn.bot{{bottom:19.7px}} .g .orn.bot{{gap:5px}}
.orn b{{display:block;width:37px;height:1px;background:#fefebf}}
.g .orn b{{background:#000;box-shadow:0 .5px 0 #fff}}
.orn img{{display:block;width:15.572px;height:24px}}'''

def back():
    return f'<div class="c" id="x"><div class="tex"><i></i></div><div class="dia"><img src="{s("diamond_big.svg")}"></div><div class="b1"></div><div class="b2"></div></div>'

def face(kind, num):
    orn = s('orn_gold.svg' if kind == 'g' else 'orn_dark.svg')
    o = lambda pos: f'<div class="orn {pos}"><b></b><img src="{orn}"><b></b></div>'
    return (f'<div class="c {kind}" id="x"><div class="tex"><i></i></div><div class="in"><div class="t">'
            f'<p class="n">{num}</p><p class="r" id="r">Rotiri</p><p class="w" id="w">Gratuite</p></div></div>{o("top")}{o("bot")}</div>')

CARDS = {'card_back': back(), 'card_gold': face('g', '200'), 'card_100': face('d', '100'),
         'card_50': face('d', '50'), 'card_5': face('d', '5')}

# ---------- background layers (67:6092 desktop, 67:6168 mobile) ----------
BG_L = f'''<div id="x" style="position:relative;width:1920px;height:1080px;overflow:hidden;background:#fff">
<img src="{s('bg1.png')}" style="position:absolute;left:0;top:0;width:1920px;height:1080px;object-fit:cover">
<img src="{s('bg2.png')}" style="position:absolute;left:calc(50% - .5px);top:50%;width:2007px;height:1120px;transform:translate(-50%,-50%);object-fit:cover">
<div style="position:absolute;right:-69px;top:-39px;width:2058px;height:1158px;backdrop-filter:blur(10px);background:linear-gradient(-90deg,rgba(0,0,0,.8) 0%,rgba(0,0,0,0) 100%)"></div>
<div style="position:absolute;left:0;bottom:0;width:1920px;height:300px;background:linear-gradient(0deg,#030022,#00000000)"></div>
<div style="position:absolute;left:0;top:0;width:1920px;height:1080px;background:#000;opacity:.4"></div></div>'''
BG_P = f'''<div id="x" style="position:relative;width:375px;height:640px;overflow:hidden;background:#fff">
<div style="position:absolute;left:calc(50% - .06px);top:0;width:1208.889px;height:680px;transform:translateX(-50%);overflow:hidden;background:#fff">
<img src="{s('bg1.png')}" style="position:absolute;left:calc(50% - .44px);top:50%;width:1138px;height:640px;transform:translate(-50%,-50%);object-fit:cover">
<img src="{s('bg2.png')}" style="position:absolute;left:calc(50% - .37px);top:calc(50% + .03px);width:1263.562px;height:705.244px;transform:translate(-50%,-50%);object-fit:cover">
<div style="position:absolute;left:0;top:0;width:100%;height:680px;background:#000;opacity:.4"></div></div>
<div style="position:absolute;left:0;top:0;width:375px;height:680px;backdrop-filter:blur(6.296px);background:linear-gradient(0deg,#030022,#00000000)"></div></div>'''

# ---------- titles (67:6112 desktop 36px/60, 67:6189 mobile 24px/44 = 48/88 at 2x), pop-up title 67:6144 ----------
def title(text, size, lh, w, deg):
    return (f'<div id="x" style="display:inline-block;padding:8px 0;width:{w}px;text-align:center;font:700 {size}px/{lh}px GP,GB;text-transform:uppercase;'
            f'background:linear-gradient({deg}deg,#f7c360 0%,#fcf097 49.982%,#f7c360 99.982%);-webkit-background-clip:text;background-clip:text;'
            f'color:transparent;-webkit-text-fill-color:transparent">{text}</div>')
TITLE_L = title('Întoarce 3 cărți identice<br>și câștigă', 64, 104, 1060, 56.23)   # Figma 36/60: 13 px on a 844x390 phone, so set at 64/104
TITLE_P = title('Întoarce 3 cărți<br>identice și câștigă', 48, 88, 676, 59.79)
POPT = '<div id="x" style="display:inline-block;padding:4px 0;width:590px;text-align:center;font:700 34px/1.2 GP,GB;text-transform:uppercase;color:#fff">Felicitări! Ai câștigat</div>'

def shot(pg, body, path, scale, css=''):
    f = TMP / 'r.html'
    f.write_text(f'<!DOCTYPE html><html><head><style>{FONTS}{css}</style></head><body>{body}</body></html>', encoding='utf-8')
    pg.goto(f.as_uri()); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(400)
    return pg

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    def page(scale, w=2000, h=1300):
        return b.new_page(viewport={'width': w, 'height': h}, device_scale_factor=scale)
    pg = page(2)
    for name, body in CARDS.items():
        shot(pg, body, None, 2, CARD_CSS)
        if pg.locator('#w').count():   # GRATUITE as wide as ROTIRI
            rw = pg.evaluate('document.getElementById("r").getBoundingClientRect().width')
            pg.evaluate('(rw)=>{const w=document.getElementById("w");w.style.fontSize="26px";'
                        'w.style.fontSize=(26*rw/w.getBoundingClientRect().width)+"px"}', rw)
            print(name, 'ROTIRI', round(rw, 2), 'GRATUITE', pg.evaluate('getComputedStyle(document.getElementById("w")).fontSize'))
        pg.locator('#x').screenshot(path=str(OUT / f'{name}.png'), omit_background=True)
    for body, name, sc in ((TITLE_L, 'title_land.png', 2), (TITLE_P, 'title_port.png', 1), (POPT, 'pop_title.png', 2)):
        pg = page(sc); shot(pg, body, None, sc); pg.locator('#x').screenshot(path=str(OUT / name), omit_background=True); pg.close()
    pg = page(1, 1920, 1080); shot(pg, BG_L, None, 1); pg.locator('#x').screenshot(path=str(TMP / 'bg_land.png')); pg.close()
    pg = page(2, 375, 640); shot(pg, BG_P, None, 2); pg.locator('#x').screenshot(path=str(TMP / 'bg_port.png')); pg.close()
    b.close()

for n, q in (('bg_land', 80), ('bg_port', 82)):
    Image.open(TMP / f'{n}.png').convert('RGB').save(OUT / f'{n}.jpg', 'JPEG', quality=q, optimize=True, progressive=True)
for n in ('title_land.png', 'title_port.png', 'pop_title.png'):   # trim the padding to the ink
    im = Image.open(OUT / n); im.crop(im.getbbox()).save(OUT / n, optimize=True)
g = Image.open(SRC / 'glow.png').convert('RGBA').resize((750, 500), Image.LANCZOS)   # pop-up glow, 500x333 at 1.5x
g.save(OUT / 'glow.png', optimize=True)
for n in Path(OUT).glob('card_*.png'):
    Image.open(n).save(n, optimize=True)
# from the cups build: pop-up offer "Txt V6", licence strip, Montserrat 900 subset. No sounds: they are synthesised
# in the template (an mp3 inside the ad stopped Google Ads from previewing the cups bundle, commit 171842a)
for n in ('offer.png', 'license.png', 'M900.woff2'):
    shutil.copy(CUPS / n, OUT / n)
# logo: the WinBoss logo of the other ads (GiftBox build, logo_2x 598x138, same artwork as Cups/InGame)
shutil.copy(ROOT / 'google-ads-giftbox' / 'build' / 'assets' / 'logo.png', OUT / 'logo.png')
total = 0
for n in sorted(OUT.iterdir()):
    sz = n.stat().st_size; total += sz
    print(f'{n.name:16} {sz:8}  {Image.open(n).size if n.suffix in (".png", ".jpg") else ""}')
print('total', total)
