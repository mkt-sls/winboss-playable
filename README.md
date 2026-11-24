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
