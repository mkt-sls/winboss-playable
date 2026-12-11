"""Rasterize the mobile WinBoss logo (Figma 46:3459, 157x35, its own artwork) at 2x with Chrome.

  python -I google-ads-cups/build/render_logo_mob.py </dev/null
  _src/cups/logo_mob.svg -> _src/cups/logo_mob_2x.png (314x70, transparent)
The mobile logo is not the desktop logo scaled: its diamond is narrower, so 157x35 != 305x71 in ratio.
"""
import os
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.normpath(os.path.join(HERE, '..', '..', '_src', 'cups'))
svg = open(os.path.join(SRC, 'logo_mob.svg'), encoding='utf-8').read()
html = '<html><body style="margin:0;background:transparent"><div id="l" style="width:157px;height:35px">' + svg + '</div></body></html>'
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    pg = b.new_page(viewport={'width': 157, 'height': 35}, device_scale_factor=2)
    pg.set_content(html)
    pg.locator('#l').screenshot(path=os.path.join(SRC, 'logo_mob_2x.png'), omit_background=True)
    b.close()
print('ok')
