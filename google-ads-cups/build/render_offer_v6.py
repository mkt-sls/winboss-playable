"""Render the pop-up offer "Txt V6" (Figma WB 41:498, page Offers 41:146) to a transparent PNG with Chrome.

  python -I google-ads-cups/build/render_offer_v6.py </dev/null  ->  _src/cups/offer_v6_2x.png

The CSS below is the Figma node's own: Gotham Pro Bold 161.98px (tracking -8.099px, gold gradients at
73.3deg / 63.3deg), FĂRĂ DEPUNERE Gotham Pro Bold 75.34px white, chip Montserrat ExtraBold 39.07px with
a 1.465px #ffffff80 border, 97.67px radius, white 16%->5% fill. Text boxes are trimmed to cap height
(text-box-trim) as in Figma, gaps 18.835 / 30.136. Rendered at scale 1164/881.83 so the PNG is 2x the
582px the card shows it at. Gotham Pro is a local font, so the offer is an image, not live text. The local gothampro_bold.ttf has no
Ă (U+0102) or Ș; those glyphs fall back to Gotham-Bold.otf, the typeface Gotham Pro is drawn after.
"""
import os
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, '..', '..', '_src', 'cups', 'offer_v6_2x.png'))
F = 'file:///C:/Users/grosu.b/AppData/Local/Microsoft/Windows/Fonts/'
G = 'linear-gradient({a}deg,#f7c360 0%,#fcf097 49.982%,#f7c360 99.982%)'
html = f'''<!DOCTYPE html><html><head><style>
@font-face{{font-family:GP;font-weight:700;src:url({F}gothampro_bold.ttf)}}
@font-face{{font-family:GB;font-weight:700;src:url({F}Gotham-Bold.otf)}}
@font-face{{font-family:MX;font-weight:800;src:url({F}Montserrat-ExtraBold.ttf)}}
html,body{{margin:0;background:transparent}}
#o{{display:inline-flex;flex-direction:column;align-items:center;gap:30.136px;width:881.835px;padding:6px 0}}
.r1{{display:flex;gap:18.835px;align-items:center;justify-content:center;font:700 161.981px/normal GP,GB;letter-spacing:-8.099px;white-space:nowrap}}
.r1 span,.fd{{text-box:trim-both cap alphabetic}}
.r1 span{{-webkit-background-clip:text;background-clip:text;color:transparent;-webkit-text-fill-color:transparent;padding:.1em 0;margin:-.1em 0}}
/* padding: the gold is painted only inside the span's box, and text-box-trim cuts that box at cap height, so the
   round overshoot of 2, 0 and O (above cap height and below the baseline) was cut flat. The padding gives the
   gold room there; the equal negative margin keeps the trimmed layout (113px row) unchanged. */
.fd{{font:700 75.34px/normal GP,GB;color:#fff;text-transform:uppercase;text-align:center}}
.chip{{position:relative;display:flex;align-items:center;padding:11.721px 21.488px;border:1.465px solid #ffffff80;border-radius:97.672px;
background:linear-gradient(180deg,#ffffff29,#ffffff0d);box-shadow:inset 0 .977px 0 #ffffff33;font:800 39.069px/1 MX;color:#fff;white-space:nowrap}}
</style></head><body><div id="o">
<div class="r1"><span style="background-image:{G.format(a=73.33)}">200</span><span style="background-image:{G.format(a=63.29)}">ROTIRI</span></div>
<div class="fd">Fără Depunere</div>
<div class="chip">+ 2 MIN. ROTIRI &amp; 25 RON FREEBET</div>
</div></body></html>'''
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    pg = b.new_page(viewport={'width': 1000, 'height': 500}, device_scale_factor=1164 / 881.835)
    tmp = os.path.normpath(os.path.join(HERE, '..', '..', 'out', 'offer_v6.html'))   # file:// page, so the local fonts load
    os.makedirs(os.path.dirname(tmp), exist_ok=True); open(tmp, 'w', encoding='utf-8').write(html)
    pg.goto('file:///' + tmp.replace(os.sep, '/')); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(300)
    print('fonts', pg.evaluate('[...document.fonts].map(f=>f.family+":"+f.status).join(" ")'))
    print('box', pg.evaluate('JSON.stringify([...document.querySelectorAll("#o>*")].map(e=>{const r=e.getBoundingClientRect();return [Math.round(r.top),Math.round(r.height),Math.round(r.width)]}))'))
    pg.locator('#o').screenshot(path=OUT, omit_background=True)
    b.close()
from PIL import Image
im = Image.open(OUT); bb = im.getbbox(); im.crop(bb).save(OUT); print('saved', im.crop(bb).size)
