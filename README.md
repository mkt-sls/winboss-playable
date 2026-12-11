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

- `google-ads/index.html` - the playable, every asset inlined (images as PNG/JPEG data URIs, Montserrat 700/800/900 as subset woff2).
- `google-ads/winboss-google-playable.zip` - the upload file (`index.html` at the zip root).
- `google-ads/build/` - `template.html`, `build.py`, `prep_assets.py`, `matte.py` and the prepared `assets/`.

## Rebuild

```sh
python -I google-ads/build/build.py --variant A </dev/null   # A, B or C = pop-up variant; writes index.html + zip
python -I google-ads/build/build.py </dev/null               # out/preview.html with all variants: open #pop-A, #pop-B, #pop-C
```

`prep_assets.py` re-creates `assets/` from Figma renders in `_src/` (gitignored). Use `get_screenshot` with `contentsOnly=true`: the plain Figma export flattens every symbol onto its section's #444 fill. Logo, license and coupon are rebuilt at 2x by `matte.py` (alpha from the 1x transparent render, colour from the 2x flattened export).

## Google Ads requirements met (support.google.com/google-ads/answer/9981650 and /12771973)

- `exitapi.js` is a literal `<script>` in `<head>`; the CTA calls `ExitApi.exit()`.
- `<meta name="ad.orientation" content="portrait,landscape">` plus `ad.size` 320x480 (when both are present, orientation wins).
- One file in the zip, about 1.5 MB (limit 5 MB). No external requests except `exitapi.js`.
- Fonts are embedded woff2 (an allowed format). SVG elements use explicit end tags. No iframes, no sound.
- License shown on the game screen and in the pop-up: L1213823W001269, 18+, Joacă responsabil.

Not verified locally: `exitapi.js` returns 200, but `window.ExitApi` stays undefined outside Google's ad container, so the CTA only logs to the console in a local preview. Run the zip through the HTML5 validator in Google Ads before launch.

---

# WinBoss "AlbaNeagra" cups - Google Ads HTML5 playable

Built from the Figma file WB, page `46:3434` (LP "AlbaNeagra": Desktop 1920x1080, Mobile 375x624, pop-up, BG symbols with the cup and the ball).

## Flow

- On load the middle cup lifts and shows the 200 ROTIRI ball, then covers it.
- AMESTECĂ shuffles the cups (7 swaps, one cup passes behind, the other in front).
- The pill "Alege paharul câștigător!" appears; whichever cup the player taps is lifted and the ball is under it.
- The pop-up shows AI CÂȘTIGAT 200 ROTIRI FĂRĂ DEPUNERE, a REVENDICĂ BONUSUL button that calls `ExitApi.exit()`, and the licence. No close button.
- Portrait uses the Mobile layout at 2x (750x1248), landscape the Desktop layout (1920x1080); the stage is scaled to fit, the blurred background fills the letterbox and the stage edge fades into it.

## Files

- `google-ads-cups/index.html` - the playable, every asset inlined.
- `google-ads-cups/winboss-cups-google-playable.zip` - the upload file (`index.html` at the zip root), about 0.9 MB.
- `google-ads-cups/build/` - `template.html`, `build.py`, `prep_assets.py`, `compose_offer.py` and the prepared `assets/`.

## Rebuild

```sh
python -I google-ads-cups/build/compose_offer.py _src/cups/offer500_2x_t.png _src/cups/offer200_2x.png </dev/null
python -I google-ads-cups/build/render_logo_mob.py </dev/null   # mobile logo, its own artwork (157x35 at 1x)
python -I google-ads-cups/build/prep_assets.py </dev/null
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
