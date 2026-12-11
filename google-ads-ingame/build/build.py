"""Inline every asset into one HTML file and zip it for Google Ads.

  python -I google-ads-ingame/build/build.py            -> out/preview.html with all 3 pop-up variants (#A/#B/#C)
  python -I google-ads-ingame/build/build.py --variant A -> google-ads-ingame/index.html + google-ads-ingame/winboss-ingame-google-playable.zip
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

# sound effects: assets/sfx-src/*.mp3 (ElevenLabs, from gen_sfx.py) -> peak-normalised to -1 dB,
# mono 22.05 kHz VBR MP3, inlined as data URIs. All mixing levels live in the page (SFX_GAIN).
import subprocess
SFX_SRC = os.path.join(A, 'sfx-src')
def sfx_uri(path):
    probe = subprocess.run(['ffmpeg', '-hide_banner', '-nostdin', '-i', path, '-af', 'volumedetect', '-f', 'null', '-'],
                           capture_output=True, text=True, stdin=subprocess.DEVNULL).stderr
    peak = float(re.search(r'max_volume: ([-0-9.]+) dB', probe).group(1))
    out = subprocess.run(['ffmpeg', '-hide_banner', '-nostdin', '-loglevel', 'error', '-i', path,
                          '-af', f'volume={-1 - peak:.1f}dB', '-ac', '1', '-ar', '22050',
                          '-c:a', 'libmp3lame', '-q:a', '6', '-map_metadata', '-1', '-f', 'mp3', '-'],
                         capture_output=True, stdin=subprocess.DEVNULL, check=True).stdout
    return 'data:audio/mpeg;base64,' + base64.b64encode(out).decode(), len(out)
sfx, sfx_bytes = {}, 0
for n in sorted(os.listdir(SFX_SRC)) if os.path.isdir(SFX_SRC) else []:
    if n.endswith('.mp3'):
        sfx[n[:-4]], size = sfx_uri(os.path.join(SFX_SRC, n))
        sfx_bytes += size
assert sfx_bytes < 80_000, f'sound effects are {sfx_bytes} bytes: shorten a clip, do not raise the bitrate'
html = html.replace('{{sfx}}', json.dumps(sfx))
print('sfx', len(sfx), 'files', sfx_bytes, 'bytes')
html = re.sub(r'\{\{(?:img|font):([\w.]+)\}\}', lambda m: uri(m.group(1)), html)
assert '{{' not in html, 'unresolved placeholder'

if variant:
    out = os.path.join(ROOT, 'google-ads-ingame', 'index.html')
    open(out, 'w', encoding='utf-8', newline='\n').write(html)
    z = os.path.join(ROOT, 'google-ads-ingame', 'winboss-ingame-google-playable.zip')
    with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        zf.write(out, 'index.html')
    print('index.html', os.path.getsize(out), 'zip', os.path.getsize(z))
else:
    os.makedirs(os.path.join(ROOT, 'out'), exist_ok=True)
    out = os.path.join(ROOT, 'out', 'preview.html')
    open(out, 'w', encoding='utf-8', newline='\n').write(html)
    print('preview', os.path.getsize(out))
