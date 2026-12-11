# ADR-0011: TikTok DoubleWheels and its Google Ads conversion

Status: Accepted (2026-11-24)

## Decision
- TikTok playable = root `index.html` + `config.json`, zip `winboss-playable.zip`, uses `playable-sdk.js` with the **all-lowercase** URL (the capital-P URL in TikTok's help returns 404, ff9f363), CTA `window.openAppStore()`, under 5 MB, campaign App Promotion -> App Install.
- The Google version is generated from it by `build_google_ads.py` into `google-ads-doublewheels/`, so the two never drift. Edit `index.html`, then rebuild.
- `index.v1..v13.html` are local snapshots (gitignored), not sources.
