"""Build the Google Ads (App campaigns, HTML5 playable) version from the TikTok index.html.

Changes against the TikTok build:
- TikTok Playable SDK script removed; Google ExitApi script added in <head>.
- <meta name="ad.orientation" content="portrait,landscape"> added (required by Google Ads).
- Landscape layout (stage 1920x1080) when the viewport is wider than tall; portrait unchanged.
- CTA calls ExitApi.exit() (falls back to openAppStore / console in preview).
- Self-closing SVG tags rewritten with explicit end tags, also inside embedded data: SVGs (Google rejects "<path ... />").
- QA-only blocks (?debug=1 TikTok safe zone, ?overlay=1 Figma ghost from _src/) stripped.
- No config.json (TikTok only).

Output: google-ads-doublewheels/index.html and winboss-playable-google-ads.zip (index.html at the zip root).
Run: python build_google_ads.py </dev/null
"""
import base64
import re
import urllib.parse
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "index.html"
OUT_DIR = ROOT / "google-ads-doublewheels"   # google-ads/ holds the InGame slot playable
OUT_HTML = OUT_DIR / "index.html"
OUT_ZIP = ROOT / "winboss-playable-google-ads.zip"

TIKTOK_SDK = '<script src="https://sf16-muse-va.ibytedtos.com/obj/union-fe-nc-i18n/playable/sdk/playable-sdk.js"></script>\n'
EXITAPI = '<script type="text/javascript" src="https://tpc.googlesyndication.com/pagead/gadgets/html5/api/exitapi.js"></script>'
META = '<meta name="ad.orientation" content="portrait,landscape">\n<meta name="ad.size" content="width=320,height=480">'

# Landscape: when the viewport is wider than tall, body gets class "L" and the stage becomes 1920x1080.
# Left column: logo, won counter, title (2 lines). Right: the whole #game layer (wheel, dog, crown, spin
# button, hand) moved as one block, so its composition stays exactly as in portrait.
OLD_FIT = """  function fit() {
    var w = window.innerWidth || document.documentElement.clientWidth;
    var h = window.innerHeight || document.documentElement.clientHeight;
    var s = Math.min(w / 1080, h / 1920);
    stage.style.transform = 'scale(' + s + ')';
  }
  fit();
  window.addEventListener('resize', fit);
  window.addEventListener('orientationchange', fit);"""
NEW_FIT = """  function fit() {
    var w = window.innerWidth || document.documentElement.clientWidth;
    var h = window.innerHeight || document.documentElement.clientHeight;
    var land = w > h;
    document.body.className = land ? 'L' : 'P';
    var s = land ? Math.min(w / 1920, h / 1080) : Math.min(w / 1080, h / 1920);
    stage.style.transform = 'scale(' + s + ')';
  }
  fit();
  window.addEventListener('resize', fit);
  window.addEventListener('orientationchange', function () { setTimeout(fit, 120); });"""

# Landscape layout from Figma WB, page "LP DoubleWheels", frame 45:1388 "desktop" (1920x1080),
# pop-ups 45:2340 / 45:2373. Figma wheel instance 700x700 = rim diameter 688.52 (same ratio as portrait:
# portrait slot 610 = Figma 700 * 688.5246/700 scaled). Blue wheel instance at (610,240) -> centre (960,590);
# red wheel instance at (1481,730) -> centre (1831,1080), half off-stage bottom-right until step 2.
# Wheelbox scale = 688.5246 / 334 = 2.06145. Red rest offset = (871,490) stage px = (422.52,237.70) wheel units.
LAND_BG = OUT_DIR / "src" / "bg_land.webp"   # Figma 45:2303 "bg" 1920x1080, webp q82
LAND_LIC = OUT_DIR / "src" / "license.png"   # from the ingame branch (google-ads/build/assets/license.png), 939x43 = 2x of 469x21.5
LAND_CSS = """/* ---------- landscape (Google Ads): stage 1920x1080, Figma 45:1388 ---------- */
#bgL{display:none}
.L #stage{width:1920px;height:1080px;margin:-540px 0 0 -960px;background:#030022}
.L #bg{display:none}
.L #bgL{display:block;left:0;top:0;width:1920px;height:1080px}
.L #game{width:1920px;height:1080px}
.L #slot{left:615.74px;top:245.74px;width:688.52px;height:688.52px}
.L #wheelbox{transform:scale(2.06145)}
.L #wBlue.out{transform:translate(-560px,40px)}
/* no transition while resting: otherwise it fades in from the portrait state (opacity .25, blur 8px) for 1.1s on load / on rotate */
.L #wRed{transform:translate(422.52px,237.7px);opacity:1;filter:none}
.L #wRed:not(.in){transition:none}
.L #wRed.in{transform:translate(0,0)}
.L #dog{left:372px;top:497px;width:412.7px;height:598px}
.L #crown{left:1043px;top:556px;width:561px;height:561px}
.L #logo{left:853px;top:46.5px;width:215px;height:51.4px}
.L #won{left:160px;top:44px;width:auto;text-align:left;font-size:26px;line-height:51px;font-weight:600}
.L #won b{font-size:38px;font-weight:500;margin-left:10px}
.L #title{top:140px;width:1920px;height:76px;font-size:54px;line-height:76px}
.L #spinw{left:703px;top:880px;width:489px;height:120px}
.L .btn{width:489px;font-size:50px}
.L #hand{left:910px;top:912px}
/* the button is 120px tall like Figma; an invisible 8px rim keeps the tap area >= 44px at 667x375 (stage scale 0.347) */
.L .btn::after{content:"";position:absolute;left:-8px;right:-8px;top:-8px;bottom:-8px}
/* licence as in the ingame branch: horizontal strip (licence no., 18+, JOACA RESPONSABIL), 469x21.5, bottom centre under the button; stays sharp over the pop-ups */
#licL{display:none}
.L #lic{display:none}
.L #licL{display:block;left:725.5px;top:1036px;width:469px;height:21.5px;z-index:50;pointer-events:none}
/* pop-ups: Figma 45:2343 card 630x380 at (645,350) = the 360x218 box at 1.75 */
.L .pop{width:1920px;height:1080px;-webkit-backdrop-filter:none;backdrop-filter:none;background:rgba(0,21,55,.35)}
.L #pop1 .bx{left:645px;top:350px;transform:scale(1.75)}
/* letterbox bands: one flat colour instead of the portrait two-tone gradient */
body.L{background:#030022}
/* final card (300 + 7 minute, 360x325 -> 630x569) and JOACA ACUM centred as one block: 569 + 40 + 120 = 729 */
.L #pop2 .bx{left:645px;top:175px;transform:scale(1.75)}
.L #ctaw{left:715.5px;top:784px;width:489px}
/* backdrop-filter mirrored the title into the lower half of the pop-up in landscape (Chrome); blur the layers themselves instead */
.L #bgL,.L #game,.L #logo,.L #won,.L #title{transition:filter .3s}
.L #stage.popon #bgL,.L #stage.popon #game,.L #stage.popon #logo,.L #stage.popon #won,.L #stage.popon #title{filter:blur(15px)}
</style>"""

OLD_CTA = """  function cta() {
    if (typeof window.openAppStore === 'function') window.openAppStore();
    else console.log('[playable] openAppStore not available (preview)');
  }"""
NEW_CTA = """  function cta() {
    if (window.ExitApi && typeof window.ExitApi.exit === 'function') window.ExitApi.exit();
    else console.log('[playable] ExitApi not available (preview)');
  }"""

QA_START = "  /* ---------- QA only: ?debug=1"
QA_END = "  $('pop1').addEventListener('click', closePop1);"


# Montserrat 700 subset (same file as the InGame playable, google-ads/build/assets/M700.woff2).
# Ink metrics per 1px of font size, measured in Chrome with canvas measureText on this file (out/calib.py):
OFFER_FONT = ROOT / "google-ads-doublewheels" / "src" / "M700.woff2"
CAP = 0.71875 + 0.015625     # ink height of "300", "ROTIRI", "GRATUITE" (ascent + descent incl. O/0 overshoot)
ASC = 0.71875                # ink ascent above the baseline
FASC, FDESC = 0.968, 0.251   # font ascent / descent (line box)
W_R, W_G = 3.421875, 5.16875  # ink width of ROTIRI / GRATUITE
L_R, L_G = 0.078125, 0.03125  # left side bearing (ink starts this far right of the text origin)
BIG, BIG_LH, GAP = 76.0, 80.0, 6.0   # "300" size and line-height (unchanged), gap between ROTIRI and GRATUITE
# final pop-up: "7 MINUTE" (kept at 46px / 54px line, top 210) and "DE ROTIRI GRATUITE" set to the same ink width
W_7, L_7, ADV_7, ASC_7 = 4.995375, 0.015625, 5.057, 0.703125   # "7 MINUTE": ink width, left bearing, advance, ink ascent
W_D, L_D, ADV_D = 10.762875, 0.078125, 10.887                    # "DE ROTIRI GRATUITE"
M7_SIZE, M7_LH, M7_TOP, M_GAP = 46.0, 54.0, 210.0, 20.0           # M_GAP = ink gap between the two lines (as before)


def offer_css():
    """CSS that sizes ROTIRI / GRATUITE from the measured metrics.
    Equal widths: g = r * W_R / W_G.  Equal height: CAP*r + GAP + CAP*g = CAP*BIG."""
    font = base64.b64encode(OFFER_FONT.read_bytes()).decode("ascii")
    h = CAP * BIG
    r = (h - GAP) / (CAP * (1 + W_R / W_G))
    g = r * W_R / W_G

    def ink_top(size, lh, asc=ASC):   # distance from the top of the line box to the top of the ink
        return (lh - (FASC + FDESC) * size) / 2 + FASC * size - asc * size

    def centre_fix(size, w, left, adv):   # move the ink (not the advance box) to the centre of the card
        return ((adv - left - w) - left) * size / 2

    f = lambda v: f"{v:.3f}".rstrip("0").rstrip(".") + "px"
    d = M7_SIZE * W_7 / W_D
    m7_ink_bottom = M7_TOP + ink_top(M7_SIZE, M7_LH, ASC_7) + (ASC_7 + CAP - ASC) * M7_SIZE
    minute_css = (
        "\n/* final pop-up: DE ROTIRI GRATUITE bold and exactly as wide as 7 MINUTE "
        f"({d:.2f}px vs 46px), {M_GAP:g}px below it; both inks centred on the card */\n"
        ".b2p{font-family:WBM700}\n"
        f".b2a{{font-family:WBM700;left:{f(centre_fix(M7_SIZE, W_7, L_7, ADV_7))}}}\n"
        f".b2b{{font-family:WBM700;font-weight:700;font-size:{f(d)};line-height:{f(d)};"
        f"top:{f(m7_ink_bottom + M_GAP - ink_top(d, d))};left:{f(centre_fix(d, W_D, L_D, ADV_D))}}}"
    )
    return (
        "/* 300 | ROTIRI / GRATUITE (Google Ads): ROTIRI and GRATUITE share one ink width, and the two lines plus the gap\n"
        f"   are exactly as tall as the ink of 300 ({h:.2f}px). ROTIRI {r:.2f}px, GRATUITE {g:.2f}px, gap {GAP:g}px. */\n"
        "@font-face{font-family:WBM700;src:url(data:font/woff2;base64," + font + ") format('woff2');font-weight:700;font-display:block}\n"
        ".row{align-items:flex-start}\n"
        f".big{{font-family:WBM700;font-weight:700;font-size:{f(BIG)};line-height:{f(BIG_LH)}}}\n"
        f".col{{position:relative;width:{f(W_R * r)};height:{f(h)};margin-top:{f(ink_top(BIG, BIG_LH))}}}\n"
        ".col span{position:absolute;font-family:WBM700;font-weight:700}\n"
        f".c1{{font-size:{f(r)};line-height:{f(r)};left:{f(-L_R * r)};top:{f(-ink_top(r, r))}}}\n"
        f".c2{{font-size:{f(g)};line-height:{f(g)};left:{f(-L_G * g)};top:{f(CAP * r + GAP - ink_top(g, g))}}}"
        + minute_css
    )


# Background music, generated in WebAudio (no audio file, no licence): a 4-bar loop in C major,
# C - Am - F - G at 124 BPM (about 7.7 s), bass + plucked arpeggio + soft hi-hat + a bell on each bar.
# Everything (music and the existing tick / fanfare) goes through one master gain, so the mute button
# silences all of it. Music starts on the first tap (browsers block sound before that), is ducked while
# the wheel spins and under the fanfare, and the whole context is suspended when the ad is hidden.
MUSIC_JS = r"""
  /* ---------- music (generated, starts on the first tap) + mute ---------- */
  var MASTER = null, MUS = null, NOISE = null, muted = false;
  var MUS_VOL = 0.55, musT = 0, musI = 0, musTimer = null;
  var S16 = 60 / 124 / 4;   // one sixteenth at 124 BPM
  var CH = [[261.63, 329.63, 392.00], [220.00, 261.63, 329.63], [174.61, 220.00, 261.63], [196.00, 246.94, 293.66]];
  var BASS = [65.41, 55.00, 87.31, 98.00];
  var ARP = [0, 1, 2, 1, 0, 1, 2, 1];   // chord-tone index per eighth
  function bus() {
    if (!MASTER) {
      MASTER = AC.createGain(); MASTER.gain.value = muted ? 0 : 1; MASTER.connect(AC.destination);
      MUS = AC.createGain(); MUS.gain.value = MUS_VOL; MUS.connect(MASTER);
      var len = Math.floor(AC.sampleRate * 0.05), buf = AC.createBuffer(1, len, AC.sampleRate), d = buf.getChannelData(0);
      for (var i = 0; i < len; i++) d[i] = Math.random() * 2 - 1;
      NOISE = buf;
    }
    return MASTER;
  }
  function mnote(freq, t0, dur, type, vol) {
    var o = AC.createOscillator(), g = AC.createGain();
    o.type = type; o.frequency.setValueAtTime(freq, t0);
    g.gain.setValueAtTime(0.0001, t0);
    g.gain.exponentialRampToValueAtTime(vol, t0 + 0.008);
    g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
    o.connect(g); g.connect(MUS);
    o.start(t0); o.stop(t0 + dur + 0.02);
  }
  function hat(t0, vol) {
    var s = AC.createBufferSource(), f = AC.createBiquadFilter(), g = AC.createGain();
    s.buffer = NOISE; f.type = 'highpass'; f.frequency.value = 7000;
    g.gain.setValueAtTime(vol, t0); g.gain.exponentialRampToValueAtTime(0.0001, t0 + 0.04);
    s.connect(f); f.connect(g); g.connect(MUS);
    s.start(t0); s.stop(t0 + 0.05);
  }
  function musStep(i, t) {          // i = sixteenth index in the 4-bar loop (0..63)
    var bar = i >> 4, pos = i & 15, c = CH[bar];
    if (pos % 2 === 0) mnote(c[ARP[pos >> 1]] * 2, t, 0.22, 'triangle', 0.10);
    if (pos === 0 || pos === 8) mnote(BASS[bar], t, 0.40, 'triangle', 0.32);
    if (pos === 6 || pos === 14) mnote(BASS[bar] * 1.5, t, 0.18, 'triangle', 0.20);
    if (pos % 4 === 2) hat(t, 0.05);
    if (pos === 0) { mnote(c[2] * 4, t, 0.9, 'sine', 0.05); mnote(c[0] * 4, t + S16 * 3, 0.6, 'sine', 0.035); }
  }
  function musTick() {
    if (!AC || AC.state !== 'running') return;
    while (musT < AC.currentTime + 0.15) { musStep(musI, musT); musI = (musI + 1) & 63; musT += S16; }
  }
  function startMusic() {
    if (!AC || musTimer) return;
    try { bus(); musT = AC.currentTime + 0.1; musI = 0; musTimer = setInterval(musTick, 25); musTick(); } catch (e) {}
  }
  function duck(level, hold) {      // lower the music to level x for hold seconds, then bring it back
    if (!MUS) return;
    try {
      var t = AC.currentTime, g = MUS.gain;
      g.cancelScheduledValues(t); g.setValueAtTime(g.value, t);
      g.linearRampToValueAtTime(MUS_VOL * level, t + 0.15);
      g.setValueAtTime(MUS_VOL * level, t + hold);
      g.linearRampToValueAtTime(MUS_VOL, t + hold + 0.8);
    } catch (e) {}
  }
  document.addEventListener('pointerdown', startMusic, true);
  document.addEventListener('touchstart', startMusic, true);
  document.addEventListener('visibilitychange', function () {
    if (!AC) return;
    try { if (document.hidden) AC.suspend(); else { AC.resume(); musT = Math.max(musT, AC.currentTime + 0.05); } } catch (e) {}
  });
  var snd = $('snd');
  function setMute(m) {
    muted = m;
    snd.classList.toggle('off', m);
    snd.setAttribute('aria-pressed', m ? 'true' : 'false');
    snd.setAttribute('aria-label', m ? 'Pornește sunetul' : 'Oprește sunetul');
    if (MASTER) { try { MASTER.gain.setTargetAtTime(m ? 0 : 1, AC.currentTime, 0.03); } catch (e) {} }
  }
  snd.addEventListener('click', function (e) { e.stopPropagation(); setMute(!muted); });
"""

# Mute button: fixed to the viewport (not the scaled stage), so it is 44x44 CSS px at every size.
SND_CSS = """#snd{position:fixed;top:max(8px,env(safe-area-inset-top));right:max(8px,env(safe-area-inset-right));z-index:100;width:44px;height:44px;padding:0;margin:0;border:1px solid rgba(225,190,118,.7);border-radius:50%;background:rgba(3,0,34,.55);color:#fff;cursor:pointer;-webkit-appearance:none;appearance:none}
#snd svg{position:absolute;left:11px;top:11px;width:22px;height:22px}
#snd .w{transition:opacity .15s}
#snd .xm{opacity:0}
#snd.off .w{opacity:0}
#snd.off .xm{opacity:1}
</style>"""

SND_HTML = """<button id="snd" type="button" aria-label="Oprește sunetul" aria-pressed="false"><svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 9.5h3.5L12 5.5v13l-4.5-4H4z" fill="currentColor"></path><path class="w" d="M15.5 9a4 4 0 0 1 0 6M18 6.5a7.5 7.5 0 0 1 0 11"></path><path class="xm" d="M16 9.5l5 5M21 9.5l-5 5"></path></svg></button>
<div id="stage">"""


def replace_once(s, old, new, what):
    n = s.count(old)
    if n != 1:
        sys.exit(f"build failed: expected 1 occurrence of {what}, found {n}")
    return s.replace(old, new)


def main():
    html = SRC.read_text(encoding="utf-8")

    html = replace_once(html, TIKTOK_SDK, "", "TikTok SDK script")
    html = replace_once(html, '<meta charset="utf-8">\n', '<meta charset="utf-8">\n' + META + "\n", "charset meta")
    html = replace_once(html, "</title>\n", "</title>\n" + EXITAPI + "\n", "</title>")
    html = replace_once(html, OLD_CTA, NEW_CTA, "cta() function")
    html = replace_once(html, OLD_FIT, NEW_FIT, "fit() function")
    html = replace_once(html, "</style>", LAND_CSS, "</style>")
    bgl = "data:image/webp;base64," + base64.b64encode(LAND_BG.read_bytes()).decode("ascii")
    html = replace_once(html, '  <div id="game">', '  <img id="bgL" class="abs" alt="" src="' + bgl + '">\n  <div id="game">', "#game div")
    licl = "data:image/png;base64," + base64.b64encode(LAND_LIC.read_bytes()).decode("ascii")
    html = replace_once(html, '  <img id="lic" ', '  <img id="licL" class="abs" alt="L1213823W001269 18+ Joacă responsabil" src="' + licl + '">\n  <img id="lic" ', "#lic img")
    html = replace_once(html, "    p.classList.add('vis');\n", "    p.classList.add('vis');\n    stage.classList.add('popon');\n", "showPop vis")
    html = replace_once(html, "    p.classList.remove('vis');\n", "    p.classList.remove('vis');\n    stage.classList.remove('popon');\n", "hidePop vis")

    # Google copy: "300 ROTIRI GRATUITE" instead of "GRATIS" (both popups)
    old_gr = '<span class="c2 g">gratis</span>'
    if html.count(old_gr) != 2:
        sys.exit(f"build failed: expected 2 occurrences of {old_gr}, found {html.count(old_gr)}")
    html = html.replace(old_gr, '<span class="c2 g">gratuite</span>')
    # 300 / ROTIRI / GRATUITE block in both pop-ups: embedded Montserrat 700, ROTIRI and GRATUITE same ink width,
    # ROTIRI + gap + GRATUITE exactly as tall as the ink of "300" (TikTok keeps the old GRATIS)
    html = replace_once(html, "</style>", offer_css() + "\n</style>", "</style> (offer block)")

    # music + mute button (Google Ads only; the TikTok build keeps tick + fanfare without music)
    html = replace_once(html, "g.connect(AC.destination);", "g.connect(bus());", "tone() output")
    html = replace_once(html, "document.addEventListener('touchstart', initAudio, true);\n",
                        "document.addEventListener('touchstart', initAudio, true);\n" + MUSIC_JS, "initAudio listeners")
    html = replace_once(html, "    initAudio();\n", "    initAudio();\n    startMusic(); duck(0.6, 3.6);\n", "spin click initAudio")
    html = replace_once(html, "      fanfare();\n", "      fanfare(); duck(0.25, 1.4);\n", "fanfare call")
    html = replace_once(html, "</style>", SND_CSS, "</style> (mute button)")
    html = replace_once(html, '<div id="stage">', SND_HTML, "#stage div (mute button)")

    a, b = html.find(QA_START), html.find(QA_END)
    if a < 0 or b < 0 or b < a:
        sys.exit("build failed: QA block markers not found")
    html = html[:a] + html[b:]

    # explicit end tags for SVG elements written as <tag ... /> (Google rejects "<path />"),
    # both in the page and inside the SVG images embedded as data: URIs
    html, n = re.subn(r"<(path|polygon|circle|rect|line|polyline|ellipse)(\s[^<>]*?)\s*/>", r"<\1\2></\1>", html)
    if re.search(r"<(?!img|meta|br|hr|input|link)[a-zA-Z][^<>]*/>", html):
        sys.exit("build failed: self-closing tag left in output")

    svg_fixed = 0

    def close_tags(svg):
        nonlocal svg_fixed
        out, k = re.subn(r"<([a-zA-Z][\w:.-]*)((?:\s[^<>]*?)?)\s*/>", r"<\1\2></\1>", svg)
        svg_fixed += k
        if re.search(r"/>", out):
            sys.exit("build failed: self-closing tag left inside an embedded SVG")
        return out

    def fix_uri(m):
        b64, raw = m.group(1), m.group(2)
        if b64:
            svg = base64.b64decode(raw).decode("utf-8")
            return "data:image/svg+xml;base64," + base64.b64encode(close_tags(svg).encode("utf-8")).decode("ascii")
        svg = urllib.parse.unquote(raw)
        return "data:image/svg+xml," + urllib.parse.quote(close_tags(svg), safe=" =:/;,.#-_'()")

    html = re.sub(r"data:image/svg\+xml(;base64)?,([^\"')]+)", fix_uri, html)

    # only the ExitApi may be loaded from outside
    ext = set(re.findall(r"""(?:src|href)\s*=\s*["'](https?://[^"']+)""", html))
    if ext != {"https://tpc.googlesyndication.com/pagead/gadgets/html5/api/exitapi.js"}:
        sys.exit(f"build failed: unexpected external references {ext}")

    OUT_DIR.mkdir(exist_ok=True)
    OUT_HTML.write_text(html, encoding="utf-8", newline="\n")

    with zipfile.ZipFile(OUT_ZIP, "w", zipfile.ZIP_DEFLATED) as z:
        z.write(OUT_HTML, "index.html")

    size = OUT_ZIP.stat().st_size
    if size > 5 * 1024 * 1024:
        sys.exit(f"build failed: zip is {size} bytes, over 5 MB")
    print(f"svg tags closed: {n} in page, {svg_fixed} in embedded images; html {len(html.encode('utf-8'))} bytes; zip {size} bytes")


if __name__ == "__main__":
    main()
