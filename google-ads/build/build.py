"""Inline every asset into one HTML file and zip it for Google Ads.

  python -I google-ads/build/build.py            -> out/preview.html with all 3 pop-up variants (#A/#B/#C)
  python -I google-ads/build/build.py --variant A -> google-ads/index.html + google-ads/winboss-google-playable.zip
Always run with stdin from /dev/null (</dev/null).
"""
import base64, json, os, re, sys, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
A = os.path.join(HERE, 'assets')
MIME = {'.png': 'image/png', '.jpg': 'image/jpeg', '.woff2': 'font/woff2'}

def uri(name):
    with open(os.path.join(A, name), 'rb') as f:
        return f'data:{MIME[os.path.splitext(name)[1]]};base64,' + base64.b64encode(f.read()).decode()

html = open(os.path.join(HERE, 'template.html'), encoding='utf-8').read()
variant = None
if '--variant' in sys.argv:
    variant = sys.argv[sys.argv.index('--variant') + 1].upper()
    for v in 'ABC':
        if v != variant:
            html = re.sub(rf'<!--VARIANT_{v}-->.*?<!--/VARIANT_{v}-->\n?', '', html, flags=re.S)
html = re.sub(r'<!--/?VARIANT_[ABC]-->\n?', '', html)

cards = {}
for n in sorted(os.listdir(A)):
    if re.match(r'[dw]_\w+\.png$', n):
        cards[n[:-4]] = uri(n)
html = html.replace('{{cards}}', json.dumps(cards))
html = re.sub(r'\{\{(?:img|font):([\w.]+)\}\}', lambda m: uri(m.group(1)), html)
assert '{{' not in html, 'unresolved placeholder'

if variant:
    out = os.path.join(ROOT, 'google-ads', 'index.html')
    open(out, 'w', encoding='utf-8', newline='\n').write(html)
    z = os.path.join(ROOT, 'google-ads', 'winboss-google-playable.zip')
    with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        zf.write(out, 'index.html')
    print('index.html', os.path.getsize(out), 'zip', os.path.getsize(z))
else:
    os.makedirs(os.path.join(ROOT, 'out'), exist_ok=True)
    out = os.path.join(ROOT, 'out', 'preview.html')
    open(out, 'w', encoding='utf-8', newline='\n').write(html)
    print('preview', os.path.getsize(out))
