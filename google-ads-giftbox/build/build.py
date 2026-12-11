"""Inline every asset into one HTML file and zip it for Google Ads (GiftBox / "LP Cadou" playable).

  python -I google-ads-giftbox/build/build.py </dev/null
  -> google-ads-giftbox/index.html + google-ads-giftbox/winboss-giftbox-google-playable.zip
Preview shortcut in the URL hash: #pop (pop-up at once).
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
# Google: no external requests except exitapi.js; no self-closing tags
ext = set(re.findall(r'(?:src|href)=["\'](https?://[^"\']+)', html)) | set(re.findall(r'url\((https?://[^)]+)\)', html))
assert ext == {'https://tpc.googlesyndication.com/pagead/gadgets/html5/api/exitapi.js'}, ext
assert not re.search(r'<[a-zA-Z][^<>]*/>', html), 'self-closing tag'
out = os.path.join(OUTDIR, 'index.html')
open(out, 'w', encoding='utf-8', newline='\n').write(html)
z = os.path.join(OUTDIR, 'winboss-giftbox-google-playable.zip')
with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
    zf.write(out, 'index.html')
assert os.path.getsize(z) <= 5 * 1024 * 1024, 'zip over 5 MB'
print('index.html', os.path.getsize(out), 'zip', os.path.getsize(z))
