# WinBoss playable ads

| Playable | Folder | Preview (GitHub Pages, main) |
|---|---|---|
| DoubleWheels, TikTok | `index.html` (root) | https://mkt-sls.github.io/winboss-playable/ |
| DoubleWheels, Google Ads | `google-ads-doublewheels/` | https://mkt-sls.github.io/winboss-playable/google-ads-doublewheels/ |
| InGame slot | `google-ads-ingame/` | https://mkt-sls.github.io/winboss-playable/google-ads-ingame/ |
| AlbaNeagra cups | `google-ads-cups/` | https://mkt-sls.github.io/winboss-playable/google-ads-cups/ |
| GiftBox (LP Cadou) | `google-ads-giftbox/` | https://mkt-sls.github.io/winboss-playable/google-ads-giftbox/ |
| GameCards | `google-ads-cards/` | https://mkt-sls.github.io/winboss-playable/google-ads-cards/ |
| ScratchCard | `google-ads-scratchcard/` | https://mkt-sls.github.io/winboss-playable/google-ads-scratchcard/ |
| Template for the next one | `template/` | https://mkt-sls.github.io/winboss-playable/template/ |

Decisions and past mistakes: [`docs/adr/`](docs/adr/README.md). New playable: [`template/README.md`](template/README.md).

---

# WinBoss "DoubleWheels" — TikTok Playable Ad

A single-file HTML5 playable ad for TikTok. The player spins a blue wheel (lands on 300 ROTIRI), closes the win popup, then spins a red wheel (lands on 7 MIN. FS). The final popup shows "300 ROTIRI GRATIS + 7 MINUTE" and a pulsing JOACĂ ACUM call to action.

## Files

- `index.html` — the playable (all assets inlined, no external requests except the TikTok Playable SDK script).
- `config.json` — TikTok playable config (portrait orientation).
- `winboss-playable.zip` — the upload file for TikTok Ads Manager (`index.html` + `config.json` at the zip root).
- `preview/winboss-playable-preview.mp4` — 1080x1920, 30 fps, silent screen recording of the full flow.

## TikTok requirements met

- Zip is well under 5 MB.
- `index.html` and `config.json` sit at the zip root.
- Uses the TikTok Playable SDK (`playable-sdk.js`).
- The SDK URL is case-sensitive and all lowercase (`.../playable/sdk/playable-sdk.js`); the capital-P form shown in TikTok's help page returns 404. Check it returns 200 before packaging.
- The CTA calls `window.openAppStore()`.
- No other external requests (images are embedded as data URIs).

## Preview locally

Serve the folder and open it in a browser, ideally with a portrait viewport or device emulation:

```sh
python -m http.server 8765 --bind 127.0.0.1
# open http://127.0.0.1:8765/index.html
```

Without the TikTok SDK, `openAppStore()` is not defined and the CTA only logs a message to the console.

## Campaign note

Create the campaign as App Promotion → App Install. The store link comes from the app selected in the campaign; the playable does not contain a store URL.

---

# WinBoss "InGame" slot - Google Ads HTML5 playable

Built from the Figma file WB: page `40:2` (LP "InGame - NoDep", Desktop 1920x1080 and Mob 375x728) and page `41:146` (offer variants). Brief: the ad behaves like the LP at https://lp.winboss.ro/casino/bonus/500-rotiri-fara-depunere/, the player gets 3 spins, and the win is 200 ROTIRI FĂRĂ DEPUNERE + 2 MIN. ROTIRI + 25 RON FREEBET, shown in a pop-up.

## Flow

- 5x3 slot, 3 tries. Each spin pays one line and one part of the offer: spin 1 = 200 ROTIRI (middle row of diamonds), spin 2 = 2 MIN. ROTIRI (V of cherries), spin 3 = 25 RON FREEBET (inverted V of crowns). A tracker under the reel fills one slot per spin.
- After spin 3 the pop-up opens with the full offer and a REVENDICĂ BONUSUL button that calls `ExitApi.exit()`.
- Portrait and landscape share one DOM: portrait uses the Mob layout at 2x (750x1456), landscape the Desktop layout (1920x1080). The stage is scaled to fit; the blurred background fills the letterbox.

## Files

- `google-ads-ingame/index.html` - the playable, every asset inlined (images as PNG/JPEG data URIs, Montserrat 700/800/900 as subset woff2).
- `google-ads-ingame/winboss-ingame-google-playable.zip` - the upload file (`index.html` at the zip root).
- `google-ads-ingame/build/` - `template.html`, `build.py`, `prep_assets.py`, `matte.py` and the prepared `assets/`.

## Rebuild

```sh
python -I google-ads-ingame/build/build.py --variant A </dev/null   # A, B or C = pop-up variant; writes index.html + zip
python -I google-ads-ingame/build/build.py </dev/null               # out/preview.html with all variants: open #pop-A, #pop-B, #pop-C
```

`prep_assets.py` re-creates `assets/` from Figma renders in `_src/` (gitignored). Use `get_screenshot` with `contentsOnly=true`: the plain Figma export flattens every symbol onto its section's #444 fill. Logo, license and coupon are rebuilt at 2x by `matte.py` (alpha from the 1x transparent render, colour from the 2x flattened export).

## Google Ads requirements met (support.google.com/google-ads/answer/9981650 and /12771973)

- `exitapi.js` is a literal `<script>` in `<head>`; the CTA calls `ExitApi.exit()`.
- `<meta name="ad.orientation" content="portrait,landscape">` plus `ad.size` 320x480 (when both are present, orientation wins).
- One file in the zip, about 1.5 MB (limit 5 MB). No external requests except `exitapi.js`.
- Fonts are embedded woff2 (an allowed format). SVG elements use explicit end tags. No iframes.
- Sound: five ElevenLabs effects inlined as MP3 data URIs inside `index.html`. The bundle cannot hold audio files, because it may only contain CSS/GIF/HTML/JPEG/JS/PNG/SVG (per /12771973). The audio context is created on the player's first touch and nothing plays before the spin button is tapped, following the note in /9981650 that sound should not start before the user interacts. Until a clip is decoded, or if decoding fails, a WebAudio-synthesised stand-in plays.

### Sound

| File (`google-ads-ingame/build/assets/sfx-src/`) | Fires on |
|---|---|
| `press.mp3` | spin button, REVENDICĂ BONUSUL |
| `spin.mp3` | looped while the reels turn |
| `stop.mp3` | each of the 5 reels landing |
| `win.mp3` | the winning line; two semitones higher on each spin |
| `bigwin.mp3` | the pop-up opening |

`gen_sfx.py` generates them with ElevenLabs (`eleven_text_to_sound_v3`; prompts and lengths are in the file). It reads `ELEVENLABS_API_KEY` from the gitignored `.env` in the repo root, which `npx -y @elevenlabs/cli@latest onboard init` writes. The key is only used at build time and never reaches the playable. It only generates missing files: pass names to redo one, for example `python google-ads-ingame/build/gen_sfx.py win </dev/null`. The five took 84 credits on 2026-12-11.

`build.py` peak-normalises each clip to -1 dB and converts it to mono 22.05 kHz VBR MP3 (39 KB for all five). It fails above 80 KB: shorten a clip rather than raising the bitrate. All mixing levels are set in one place, `SFX_GAIN` in `template.html`.
- License shown on the game screen and in the pop-up: L1213823W001269, 18+, Joacă responsabil.

Not verified locally: `exitapi.js` returns 200, but `window.ExitApi` stays undefined outside Google's ad container, so the CTA only logs to the console in a local preview. Run the zip through the HTML5 validator in Google Ads before launch.

---

# WinBoss "AlbaNeagra" cups - Google Ads HTML5 playable

Built from the Figma file WB, page `46:3434` (LP "AlbaNeagra": Desktop 1920x1080, Mobile 375x624, pop-up, BG symbols with the cup and the ball).

## Flow

- On load the middle cup lifts and shows the 200 ROTIRI ball, then covers it.
- AMESTECĂ shuffles the cups (7 swaps, one cup passes behind, the other in front).
- The pill "Alege paharul câștigător!" appears; whichever cup the player taps is lifted and the ball is under it. A cup takes taps only on its drawn outline (polygon from `cup_hit_poly.py`), not on the transparent rest of its 432x431 box, which overlaps the neighbouring cups.
- The pop-up shows the offer "Txt V6" from the Offers page (41:146): 200 ROTIRI FĂRĂ DEPUNERE + 2 MIN. ROTIRI & 25 RON FREEBET (earlier: AI CÂȘTIGAT 200 ROTIRI FĂRĂ DEPUNERE, from compose_offer.py + align_offer.py), a REVENDICĂ BONUSUL button that calls `ExitApi.exit()`, and the licence. No close button.
- Sound: six effects synthesised in code with WebAudio (`SYN` in `template.html`), no audio files in the ad: a click on AMESTECĂ, a noise whoosh per swap, a metal knock when the cups stop, a rising sparkle on the lift, a two-note coin for the win, a C-major fanfare with sparkles when the pop-up opens. They replaced six Mixkit mp3s that were inlined as base64, after Google Ads showed "Can't preview this asset because this format isn't supported"; the client's refresh a few minutes later showed the preview working, so the mp3s were not the cause (ADR-0004). `prep_sfx.py` and `assets/sfx_*.mp3` are no longer used by the build. The audio context is created on the first tap, so the intro is silent (Google, support.google.com/google-ads/answer/9981650: "Sound should not be enabled before the user interacts with a Playable ad."). A 44px speaker button at the top right mutes and unmutes.
- Portrait uses the Mobile layout at 2x (750x1248), landscape the Desktop layout (1920x1080); the stage is scaled to fit, the blurred background fills the letterbox and the stage edge fades into it.

## Files

- `google-ads-cups/index.html` - the playable, every asset inlined.
- `google-ads-cups/32585 - [Winboss][HTML5][Ads] - Cups.zip` - the upload file (`index.html` at the zip root), about 0.9 MB.
- `google-ads-cups/build/` - `template.html`, `build.py`, `prep_assets.py`, `compose_offer.py` and the prepared `assets/`.

## Rebuild

```sh
python -I google-ads-cups/build/compose_offer.py _src/cups/offer500_2x_t.png _src/cups/offer200_2x.png </dev/null
python -I google-ads-cups/build/align_offer.py _src/cups/offer200_2x.png _src/cups/offer200_2x_aligned.png </dev/null   # 200 spans ROTIRI top to label bottom
python -I google-ads-cups/build/render_logo_mob.py </dev/null   # mobile logo, its own artwork (157x35 at 1x)
python -I google-ads-cups/build/render_offer_v6.py </dev/null   # pop-up offer "Txt V6" (Figma 41:498): 200 ROTIRI, FĂRĂ DEPUNERE, + 2 MIN. ROTIRI & 25 RON FREEBET
python -I google-ads-cups/build/cup_hit_poly.py google-ads-cups/build/assets/cup.png </dev/null   # cup tap-area polygon for template.html, rerun if the cup art changes
python -I google-ads-cups/build/prep_assets.py </dev/null
python -I google-ads-cups/build/prep_sfx.py </dev/null      # trims and levels the Mixkit wavs from _src/cups/mixkit (unused since the sounds are synthesised)
python -I google-ads-cups/build/build.py </dev/null    # writes index.html + zip; #pick or #pop in the URL skip ahead
```

How the assets were made (sources in `_src/cups`, gitignored):
- Background without cups: the BG symbols have the cups baked in, so a detached copy was placed on a temporary Figma page, the cups hidden, exported (desktop 1x, mobile 2x), and the page deleted.
- Exports must come from a page whose background is transparent; on a page with a grey background Figma flattens the PNG onto it.
- Ball: its text is DM Sans (available in Figma), so "500" was edited to "200" on the copy before export.
- Pop-up offer: Gotham Pro is not available in Figma, so `compose_offer.py` redraws "200" with the local Gotham Pro Bold at the measured size of the Figma "500" and copies its gradient row by row.
- Cup shadow: in Figma "chadow under cup" is a black ellipse in blend mode saturation, so it only greys the platform. A transparent export flattens it to a black ring, so `prep_assets.py` removes it from `cup.png` (alpha from the raw cup fill `cup_body_raw.png`) and the template draws it as its own element with `mix-blend-mode:saturation`.
- Fonts: Spectral 600/800 (title, pill) and Montserrat 900 (buttons) as subset woff2. Logo and licence come from the InGame build.

## Google Ads requirements

- `exitapi.js` is a literal `<script>` in `<head>`; the CTA calls `ExitApi.exit()`.
- `<meta name="ad.orientation" content="portrait,landscape">` plus `ad.size` 320x480.
- One file in the zip, about 0.9 MB (limit 5 MB). The only external request is `exitapi.js`.
- Licence on the game screen and in the pop-up: L1213823W001269, 18+, Joacă responsabil.

Not verified locally: `window.ExitApi` stays undefined outside Google's ad container, so in a local preview the CTA only logs to the console. Run the zip through the HTML5 validator in Google Ads before launch.

---

# WinBoss "GiftBox" (LP Cadou) - Google Ads HTML5 playable

Built from the Figma file WB, page `61:4887` "29812 - [Winboss][LP] - LP Cadou" (Desktop 1925x960, Mob 375x701, promo-popup `61:5427`), and behaves like the LP at https://lp.winboss.ro/casino/online/cadou-rotiri-gratuite-fara-depunere/.

## Flow

- "Alege cadoul și câștigă" over the offer (200 ROTIRI FĂRĂ DEPUNERE + 2 MIN. ROTIRI | 25 RON FREEBET FĂRĂ DEPUNERE), three gift boxes on the glass table, an arrow bobbing over each. The boxes shake one after another while waiting, as on the LP.
- Any box wins: the tapped box shakes, bursts open in a gold light with sparkles, the other two dim, then the pop-up opens. Taps after the first are ignored.
- Pop-up: the Figma promo-popup (FELICITĂRI! AI CÂȘTIGAT, 200 ROTIRI FĂRĂ DEPUNERE + 2 MIN. ROTIRI | 25 RON FREEBET, FĂRĂ DEPUNERE). The LP's email field and "Vreau rotirile" button are replaced by one REVENDICĂ BONUSUL button that calls `ExitApi.exit()` (an ad cannot collect an email; owner's choice on 2026-12-11), then the licence. No close button.
- Header: logo only; the LP's "Conectare" button is left out (owner's choice).
- The background keeps the woman from the LP, as the owner asked. Google Ads may still flag it under its sexual-content policy; that risk was accepted on 2026-12-11.
- Sound: the Mixkit clips of the cups playable (tap, knock, lift, win, fanfare), created on the first tap, plus the 44px mute button top right.
- Portrait uses the Mob layout at 2x (750x1402), landscape the Desktop layout (1925x960).

## Files

- `google-ads-giftbox/index.html` - the playable, every asset inlined.
- `google-ads-giftbox/winboss-giftbox-google-playable.zip` - the upload file (`index.html` at the zip root), about 1.9 MB.
- `google-ads-giftbox/build/` - `template.html`, `build.py`, `prep_assets.py` and the prepared `assets/`.

## Rebuild

```sh
python -I google-ads-giftbox/build/prep_assets.py </dev/null   # from Figma renders in _src/giftbox (gitignored)
python -I google-ads-giftbox/build/build.py </dev/null         # writes index.html + zip; #pop in the URL opens the pop-up at once
```

How the assets were made: every image is a `get_screenshot contentsOnly=true` render. The BG symbols have the table, boxes and arrows baked in, so instances were placed on a temporary Figma page with their "Object" group hidden, and the page was deleted. `get_screenshot` never renders above a node's own size, so the 2x images come from copies rescaled x2 on that page. Text (Gotham Pro, Spectral, Gotham Office Narrow) stays as Figma renders; only the button text is live (Inter ExtraBold subset, the Figma button font).

## Google Ads requirements

- `exitapi.js` is a literal `<script>` in `<head>`; the CTA calls `ExitApi.exit()` (checked with a stubbed ExitApi: one tap, one exit).
- `<meta name="ad.orientation" content="portrait,landscape">` plus `ad.size` 320x480.
- One file in the zip, about 1.9 MB (limit 5 MB). The only external request is `exitapi.js`; `build.py` fails on any other URL, a self-closing tag or a zip over 5 MB.
- Licence on the game screen and in the pop-up: L1213823W001269, 18+, Joacă responsabil (the same number is in the LP footer).

Not verified locally: `window.ExitApi` stays undefined outside Google's ad container. Run the zip through the HTML5 validator in Google Ads before launch.

---

# WinBoss "DoubleWheels" - Google Ads version (App campaigns, HTML5 playable)

Built from the TikTok `index.html` by `build_google_ads.py`, so both stay identical in look and flow. After changing `index.html`, rebuild:

```sh
python build_google_ads.py </dev/null
```

Output:

- `google-ads-doublewheels/index.html` — the Google Ads playable (`google-ads-ingame/` is the InGame slot playable).
- `google-ads-doublewheels/32583 - [Winboss][HTML5][Ads] - 2 Wheels.zip` — the upload file, named by the build (ADR-0009) (`index.html` at the zip root, no `config.json`).

What the build changes against the TikTok version:

- Removes the TikTok Playable SDK script and loads Google's ExitApi in `<head>` (`https://tpc.googlesyndication.com/pagead/gadgets/html5/api/exitapi.js`).
- Adds `<meta name="ad.orientation" content="portrait,landscape">` and `<meta name="ad.size" content="width=320,height=480">`.
- Landscape layout from Figma (WB, page LP DoubleWheels, frame `45:1388` desktop 1920x1080, pop-ups `45:2340` / `45:2373`): when the screen is wider than tall the stage becomes 1920x1080 with the Figma background `45:2303` (`google-ads-doublewheels/src/bg_land.webp`). Counter top left, logo top centre, licence strip bottom centre (same image as the InGame playable), title under the logo, blue wheel centred, red wheel half visible bottom right until the second spin, dog left, crown right, ÎNVÂRTE 489x120. Pop-up card 630x380 at (645,350); the final card (300 + 7 minute) and JOACĂ ACUM are centred together. Each button has an invisible 8px rim so the tap area stays at least 44 px at 667x375. Portrait is unchanged.
- In landscape the pop-up blurs the layers behind it with `filter: blur` instead of `backdrop-filter`, which mirrored the title into the lower half of the pop-up in Chrome.
- Pop-up offer block (both pop-ups): 300, ROTIRI and GRATUITE in embedded Montserrat 700 (`google-ads-doublewheels/src/M700.woff2`, the InGame subset). GRATUITE is set smaller so its letters are exactly as wide as ROTIRI, and ROTIRI + 6px + GRATUITE are exactly as tall as 300 (ROTIRI 41.15px, GRATUITE 27.24px, from ink metrics measured in Chrome; sizes are computed in `offer_css()`). Checked on pixels: differences under 0.6px. Final pop-up: DE ROTIRI GRATUITE is bold at 21.35px so it is exactly as wide as 7 MINUTE (46px), 20px below it, both centred on the card.
- The CTA (JOACĂ ACUM button and the final popup) calls `ExitApi.exit()`.
- No background music (a generated WebAudio loop was tried in commit 5518bac and removed on 2026-12-11 at the owner's request). Sound is only the wheel tick and the win fanfare from the TikTok build, starting on the first tap and suspended while the ad is hidden. A 44x44 mute button sits in the top-right corner of the viewport (outside the scaled stage) and silences both. Google only.
- Copy: "300 ROTIRI GRATUITE" instead of "GRATIS" in both popups (Google only; TikTok keeps GRATIS).
- Rewrites self-closing SVG tags (`<path ... />`) with explicit end tags, in the page and inside the 4 SVG images embedded as data URIs (770 tags); Google rejects inline ending tags. The rewritten images render pixel-identical to the originals.
- Keeps both `ad.orientation` and `ad.size`: when both are present Google uses `ad.orientation`, and its "missing a primary .HTML file" error looks for an `ad.size` tag (support.google.com/google-ads/answer/12771973).
- Strips the QA-only `?debug=1` and `?overlay=1` blocks (the overlay referenced `_src/` files that are not in the zip).
- Fails the build if any other external URL appears, a self-closing tag is left, or the zip is over 5 MB.

Google requirements (support.google.com/google-ads/answer/9981650): zip at most 5 MB and 512 files, UTF-8, orientation meta tag, ExitApi for the exit, no external requests except the ExitApi (and Google-hosted fonts/libraries), sound only after the first tap (already the case: WebAudio starts on the first tap).

HTML5/Playable ads cannot serve in App campaigns for pre-registration or for engagement; use an App campaign for installs.

Check before launch: Google Ads policy restricts gambling ads (certification per target country, here Romania). Not verified against the policy page when this build was made.

---

# WinBoss "GameCards" - Google Ads HTML5 playable

Built from the Figma file WB, page `63:5976` "19439 - [Winboss][LP] - GameCards" (desktop `67:6091` 1920x1080, mobile `67:6167` 375x640, card symbols `67:5981`, pop-up `67:6138`).

## Flow

- 9 face-down cards in a 3x3 grid, "Întoarce 3 cărți identice și câștigă". The closed cards breathe in turn while the player may pick.
- Whichever card is tapped, the faces come in a fixed order: gold, 100, gold, gold. The gold card says 200 ROTIRI GRATUITE (Figma: 500 ROTIRI GRATIS); the dark ones 100 / 50 / 5 ROTIRI GRATUITE.
- On the 3rd gold card the three gold cards grow, the 5 cards still closed turn over dimmed (50, 5, 100, 50, 5, never a 4th gold), and the pop-up opens after 1.9 s.
- Pop-up: "Felicitări! Ai câștigat", the offer "Txt V6" (the same `offer.png` as the cups ad: 200 ROTIRI FĂRĂ DEPUNERE + 2 MIN. ROTIRI & 25 RON FREEBET), REVENDICĂ BONUSUL calling `ExitApi.exit()`, and the licence. The Figma email form and Google sign-in are left out: an ad can only exit.
- Logo: the WinBoss logo of the other ads (serif WIN◇BOSS with the silver diamond, `google-ads-giftbox/build/assets/logo.png`), not the bold `01a_logo` of this Figma page (owner, 2026-12-11). Mobile 277x64 at 2x.
- Landscape header larger than Figma (owner, 2026-12-11): Figma's 360x79 logo and 36px title shrink to about 28 px and 13 px on a 844x390 phone (stage x0.36). Logo 480x111 and title 64/104 (972x182), centred on x 575, so on that phone the title is about 23 px.
- Sound: synthesised in code with the cups `SYN` functions (flip, wrong card, gold card, pop-up), no audio file in the ad. The pop-up sound is its own: a bell arpeggio G5 C6 E6 G6 C7 then a soft C major chord (the cups fanfare sounded strange to the owner). (Commit 171842a blamed the cups mp3s for a missing Google Ads preview; that was a processing delay, ADR-0004.) Built on the first tap; 44 px mute button top right.
- Card flip: `.flip` turns with a 0.6 s transition. Its transform must never also be driven by a keyframe animation: the idle breathe first ran on `.flip`, and when a tap removed it and set `rotateY(180deg)` in the same step Chrome jumped straight to the open card (measured 33 ms after the tap). The breathe now runs on `.card`, the win pop too.
- Portrait is the mobile frame at 2x, 750 wide; its height follows the phone (750 x screen ratio, 1280 to 1800), so a 390x844 phone gets a 750x1623 stage instead of empty bands above and below (owner, 2026-12-11). `layoutP()` shares the extra height out: logo and title grow up to 20%, the cards grow up to a 680-wide grid (109x145 px cards on 390x844, were about 100x134) and sit midway between title and licence. Landscape is the desktop frame, 1080 high; its width follows the phone too (1920 to 2500), so a 844x390 phone gets 2337x1080 instead of empty bands at the sides. `layoutL()` grows the cards (grid height up to 820: 70x93 px cards on 844x390, were about 54x72), logo and title up to 15%, and centres text column, gap and grid on the stage. The stage is scaled to fit and fades into a blurred copy of the background.

## Files

- `google-ads-cards/index.html` - the playable, every asset inlined (about 0.78 MB).
- `google-ads-cards/32587 - [Winboss][HTML5][Ads] - Cards.zip` - the upload file (`index.html` at the zip root, about 0.62 MB).
- `google-ads-cards/build/` - `template.html`, `build.py`, `prep_assets.py` and the prepared `assets/`.

## Rebuild

```sh
python -I google-ads-cards/build/prep_assets.py </dev/null   # renders bg, cards, titles from _src/cards with Chrome; logo from GiftBox
python -I google-ads-cards/build/build.py </dev/null         # writes index.html + zip; #win or #pop in the URL skip ahead
```

`_src/cards` (gitignored) holds the Figma downloads: `bg1.png`, `bg2.png`, `cardback.jpg`, `diamond_big.svg`, `orn_gold.svg`, `orn_dark.svg`, `glow.png`. The card text is Gotham Pro Black, a local font that is not embedded, so cards and titles are images; Gotham Pro has no Ă, Ș or Ț, which fall back to Gotham Bold/Black. GRATUITE is sized to the width of ROTIRI above it (18.94 px on a 150 px card).

## Google Ads requirements

- `exitapi.js` is a literal `<script>` in `<head>`; the CTA calls `ExitApi.exit()`.
- `<meta name="ad.orientation" content="portrait,landscape">` plus `ad.size` 320x480.
- One file in the zip; the only external request is `exitapi.js`; no self-closing tags.
- Licence on the game screen and in the pop-up: L1213823W001269, 18+, Joacă responsabil.
- Tap targets at 480x320: each card takes 44 px (card 37.5 px plus half the gap), the sound button 44x44.

Not verified locally: `window.ExitApi` stays undefined outside Google's ad container, so in a local preview the CTA only logs to the console. Run the zip through the HTML5 validator in Google Ads before launch.

---

# WinBoss "ScratchCard" - Google Ads HTML5 playable

Built from the Figma file WB, page `70:7336` "32590 - [Winboss][UI/UX][Ads] - Scratch Card" (desktop `70:7337` / `70:7431` / `70:7700`, mobile `70:7518` / `70:7604` / `70:7796`, symbols `70:7845`, button `70:7867`). Zip named from the brief: ticket 32589.

## Flow

- Title RĂZUIEȘTE ȘI CÂȘTIGĂ, a gold scratch card with six "?" and the strip "Găsește 3 simboluri identice și ia bonusul!".
- The player scratches with a finger or the mouse (a canvas over the card, erased inside the inner rectangle only, so the gold frame stays), or taps "Răzuiește automat", which scratches the card in a zig-zag in about 1.4 s.
- At 55% of the card scratched (counted on a 24x16 grid, no pixel reads) the foil fades. Under it, fixed in code: cherry, 200 ROTIRI, bell / 200 ROTIRI, seven, 200 ROTIRI (Figma "2 · revealed"). Only the winning coins say 200 ROTIRI (brief). They grow and glow, the other three dim.
- The pop-up opens 1.9 s after the reveal: the Figma pop-up (dark card, glow) with the full offer from the brief: FELICITĂRI! AI CÂȘTIGAT, 200 ROTIRI, FĂRĂ DEPUNERE, + 2 MIN. ROTIRI & 25 RON FREEBET, REVENDICĂ BONUSUL calling `ExitApi.exit()`, and the licence under it (ADR-0007). The game behind blurs.
- Sound: synthesised in code (template `SYN` plus a short "scratch" noise, the glass-bell pop-up), built on the first tap; 44 px mute button top right.
- Portrait is the mobile frame at 2x (750x1456), landscape the desktop frame (1920x1080). On landscape phones (height up to 540) the hint strip and the button are enlarged, because Figma's 22 px hint text is 8 px at 844x390 (ADR-0005).

## Files

- `google-ads-scratchcard/index.html` - the playable, every asset inlined (about 1.9 MB).
- `google-ads-scratchcard/32589 - [Winboss][HTML5][Ads] - ScratchCard.zip` - the upload file (about 1.4 MB).
- `google-ads-scratchcard/build/` - `template.html`, `build.py`, `prep_assets.py` and the prepared `assets/`.

## Rebuild

```sh
python -I google-ads-scratchcard/build/prep_assets.py </dev/null   # Figma renders in _src/scratchcard -> assets, font subsets
python -I google-ads-scratchcard/build/build.py </dev/null         # writes index.html + zip; #revealed or #pop in the URL skip ahead
```

`_src/scratchcard` (gitignored) holds the Figma renders listed in `prep_assets.py`. Text in Gotham Pro (title, hint, pop-up offer) is image; the two button labels are live Montserrat (SemiBold, Bold) subsets.

## Google Ads requirements

- `exitapi.js` is a literal `<script>` in `<head>`; the CTA calls `ExitApi.exit()`. One CTA tap = one exit (tested with a stubbed ExitApi).
- `<meta name="ad.orientation" content="portrait,landscape">` only, no `ad.size` (ADR-0003).
- One file in the zip; the only external request is `exitapi.js`; no self-closing tags; checked by `build.py`.
- Licence on the game screen and in the pop-up: L1213823W001269, 18+, Joacă responsabil.
- Tap targets measured at 480x320: "Răzuiește automat" 53 px high, CTA 56 px, sound 44x44; the card itself is the scratch area.

Not verified locally: `window.ExitApi` outside Google's ad container, the Google Ads preview and HTML5 validator, policy review.
