"""Inline every asset into one HTML file, check it against the Google Ads HTML5 rules, and zip it.

Template for a new WinBoss Google Ads playable. Copy the whole template/ folder to google-ads-<name>/,
set the three constants below, then:

  python -I google-ads-<name>/build/build.py </dev/null
  -> google-ads-<name>/index.html + google-ads-<name>/<ZIP_NAME>

Placeholders in template.html: {{img:x.png}} {{img:x.jpg}} {{font:x.woff2}} {{svg:x.svg}}, files in build/assets/.
Each check below exists because a past build shipped without it: see docs/adr/.
"""
import base64, os, re, zipfile

# ---- set per playable -------------------------------------------------------------------------------
# ADR-0009: the client's ticket name, written by the build, never renamed by hand afterwards
ZIP_NAME = '00000 - [Winboss][HTML5][Ads] - Template.zip'
# ADR-0003, client spec: 'portrait,landscape' for an ad that adapts, 'portrait' or 'landscape' for a one-way variant
ORIENTATION = 'portrait,landscape'
# ADR-0007: licence that must appear (alt text) on the game screen and in the pop-up
LICENCE = 'L1213823W001269'
# ------------------------------------------------------------------------------------------------------

HERE = os.path.dirname(os.path.abspath(__file__))
OUTDIR = os.path.normpath(os.path.join(HERE, '..'))
A = os.path.join(HERE, 'assets')
EXITAPI = 'https://tpc.googlesyndication.com/pagead/gadgets/html5/api/exitapi.js'
# ADR-0004: no audio MIME types here on purpose. Sound is synthesised in code.
MIME = {'.png': 'image/png', '.jpg': 'image/jpeg', '.svg': 'image/svg+xml', '.woff2': 'font/woff2'}


def uri(name):
    ext = os.path.splitext(name)[1]
    assert ext in MIME, f'{name}: {ext} is not allowed in a Google Ads playable (ADR-0002, ADR-0004)'
    with open(os.path.join(A, name), 'rb') as f:
        return f'data:{MIME[ext]};base64,' + base64.b64encode(f.read()).decode()


html = open(os.path.join(HERE, 'template.html'), encoding='utf-8').read()
assert ORIENTATION in ('portrait,landscape', 'portrait', 'landscape'), ORIENTATION
html = html.replace('<!--ORIENTATION-->', f'<meta name="ad.orientation" content="{ORIENTATION}">')
html = re.sub(r'\{\{(?:img|font|svg):([\w.-]+)\}\}', lambda m: uri(m.group(1)), html)

errors = []
def check(ok, msg):
    if not ok:
        errors.append(msg)

check('{{' not in html, 'unresolved {{placeholder}}')
# ADR-0002: exitapi.js is the only external request, as a literal <script> in <head>, and the CTA calls ExitApi.exit()
ext = set(re.findall(r'(?:src|href)=["\'](https?://[^"\']+)', html)) | set(re.findall(r'url\(["\']?(https?://[^)"\']+)', html))
check(ext == {EXITAPI}, f'external URLs must be exactly exitapi.js, found {sorted(ext)}')
head = html.split('</head>')[0]
check(f'<script type="text/javascript" src="{EXITAPI}"></script>' in head, 'exitapi.js script tag missing from <head>')
check('ExitApi.exit()' in html, 'no ExitApi.exit() call')
# ADR-0002: Google rejects self-closing tags, also inside inline SVG
check(not re.search(r'<[a-zA-Z][^<>]*/>', html), 'self-closing tag (write <path ...></path>)')
check('<iframe' not in html.lower(), 'iframe')
# ADR-0003
check(head.count('name="ad.orientation"') == 1 and f'content="{ORIENTATION}"' in head, 'exactly one ad.orientation meta')
check('ad.size' not in head, 'ad.size: the client wants only ad.orientation (ADR-0003)')
# ADR-0004: an mp3 inlined as data:audio left the Cups bundle with no preview in Google Ads (commit 171842a)
check('data:audio' not in html, 'data:audio found: synthesise the sound in code (ADR-0004)')
check('AudioContext' not in html or 'pointerdown' in html, 'AudioContext must be created on the first tap')
# ADR-0007
check(html.count(LICENCE) >= 2, f'licence {LICENCE} must be on the game screen and in the pop-up')
# text checks run on the page without data URIs, so base64 can never match by chance
text = re.sub(r'data:[^"\')]+', '', html)
check(not re.search(r'\bGRATIS\b', text, re.I), 'GRATIS: Google copy says GRATUITE (ADR-0007)')
visible = re.sub(r'<script.*?</script>|<style.*?</style>|<!--.*?-->', '', text, flags=re.S)
check('—' not in visible, 'em-dash in visible text')

if errors:
    raise SystemExit('BUILD FAILED\n- ' + '\n- '.join(errors))

out = os.path.join(OUTDIR, 'index.html')
open(out, 'w', encoding='utf-8', newline='\n').write(html)
z = os.path.join(OUTDIR, ZIP_NAME)
with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
    zf.write(out, 'index.html')
# ADR-0002: Google limit is 5 MB
assert os.path.getsize(z) <= 5 * 1024 * 1024, 'zip over 5 MB'
print('index.html', os.path.getsize(out), 'bytes;', ZIP_NAME, os.path.getsize(z), 'bytes')
