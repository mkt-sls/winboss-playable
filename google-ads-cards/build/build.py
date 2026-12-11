"""Inline every asset into one HTML file and zip it for Google Ads (cards / GameCards playable).

  python -I google-ads-cards/build/build.py </dev/null
  -> google-ads-cards/index.html + google-ads-cards/32587 - [Winboss][HTML5][Ads] - Cards.zip
Preview shortcuts in the URL hash: #win (plays the 4 taps), #pop (pop-up at once).
"""
import base64, os, re, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
OUTDIR = os.path.normpath(os.path.join(HERE, '..'))
A = os.path.join(HERE, 'assets')
MIME = {'.png': 'image/png', '.jpg': 'image/jpeg', '.woff2': 'font/woff2', '.mp3': 'audio/mpeg'}

def uri(name):
    with open(os.path.join(A, name), 'rb') as f:
        return f'data:{MIME[os.path.splitext(name)[1]]};base64,' + base64.b64encode(f.read()).decode()

html = open(os.path.join(HERE, 'template.html'), encoding='utf-8').read()
html = re.sub(r'\{\{(?:img|font|snd):([\w.]+)\}\}', lambda m: uri(m.group(1)), html)
assert '{{' not in html, 'unresolved placeholder'
out = os.path.join(OUTDIR, 'index.html')
open(out, 'w', encoding='utf-8', newline='\n').write(html)
z = os.path.join(OUTDIR, '32587 - [Winboss][HTML5][Ads] - Cards.zip')
with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
    zf.write(out, 'index.html')
print('index.html', os.path.getsize(out), 'zip', os.path.getsize(z))
