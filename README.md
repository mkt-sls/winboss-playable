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
- Fonts are embedded woff2 (an allowed format). SVG elements use explicit end tags. No iframes.
- Sound: five ElevenLabs effects inlined as MP3 data URIs inside `index.html`. The bundle cannot hold audio files, because it may only contain CSS/GIF/HTML/JPEG/JS/PNG/SVG (per /12771973). The audio context is created on the player's first touch and nothing plays before the spin button is tapped, following the note in /9981650 that sound should not start before the user interacts. Until a clip is decoded, or if decoding fails, a WebAudio-synthesised stand-in plays.

### Sound

| File (`google-ads/build/assets/sfx-src/`) | Fires on |
|---|---|
| `press.mp3` | spin button, REVENDICĂ BONUSUL |
| `spin.mp3` | looped while the reels turn |
| `stop.mp3` | each of the 5 reels landing |
| `win.mp3` | the winning line; two semitones higher on each spin |
| `bigwin.mp3` | the pop-up opening |

`gen_sfx.py` generates them with ElevenLabs (`eleven_text_to_sound_v3`; prompts and lengths are in the file). It reads `ELEVENLABS_API_KEY` from the gitignored `.env` in the repo root, which `npx -y @elevenlabs/cli@latest onboard init` writes. The key is only used at build time and never reaches the playable. It only generates missing files: pass names to redo one, for example `python google-ads/build/gen_sfx.py win </dev/null`. The five took 84 credits on 2026-12-11.

`build.py` peak-normalises each clip to -1 dB and converts it to mono 22.05 kHz VBR MP3 (39 KB for all five). It fails above 80 KB: shorten a clip rather than raising the bitrate. All mixing levels are set in one place, `SFX_GAIN` in `template.html`.
- License shown on the game screen and in the pop-up: L1213823W001269, 18+, Joacă responsabil.

Not verified locally: `exitapi.js` returns 200, but `window.ExitApi` stays undefined outside Google's ad container, so the CTA only logs to the console in a local preview. Run the zip through the HTML5 validator in Google Ads before launch.
