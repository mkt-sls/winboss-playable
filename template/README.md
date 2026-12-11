# Template for a new WinBoss Google Ads playable

`template/build/` is a working skeleton: it builds, passes every check in `build.py`, and previews at
https://mkt-sls.github.io/winboss-playable/template/ (`#pop` opens the pop-up). Decisions behind it: `docs/adr/`.

## Start a new playable

1. `git fetch` and cut `design-mkt-1/<Name>` from `origin/main` in its own worktree (ADR-0001).
2. Copy `template/` to `google-ads-<name>/`.
3. In `build/build.py` set `ZIP_NAME` from the ticket (ADR-0009) and `ORIENTATION` (portrait,landscape / portrait / landscape, ADR-0003).
4. Put Figma renders in `_src/<name>/` and write `build/prep_assets.py` to turn them into `build/assets/` (ADR-0006).
5. In `build/template.html` set the two stage sizes (CSS and `STAGE`), replace the `#game` block, keep sound, pop-up, licence, ExitApi, fit as they are.
6. `python -I google-ads-<name>/build/build.py </dev/null` until it passes.
7. Check at 390x844, 320x568, 844x390, 480x320, 1920x1080, then the pre-flight table (ADR-0010).
8. Add a section to the root README, commit, PR, merge, send the Pages link.

## Ask with the brief (before building)

- Ticket number for the zip name.
- Which offer: default is Txt V6 (200 ROTIRI FĂRĂ DEPUNERE + 2 MIN. ROTIRI & 25 RON FREEBET).
- Which logo, if the Figma page has its own (default: the serif WinBoss logo).
- Orientations: both in one zip, or separate portrait / landscape zips too.
- Anything on the LP an ad cannot do (email, login): confirm it is dropped.

## Shared assets in `build/assets/`

| File | What |
|---|---|
| `logo.png` | serif WinBoss logo, 598x138 (2x) |
| `license.png` | L1213823W001269 / 18+ / Joacă responsabil strip, 939x43 |
| `offer.png` | "Txt V6" offer, 1123x389 (2x) |
| `M900.woff2` | Montserrat 900 subset for button text |
| `bg_port.jpg`, `bg_land.jpg` | flat placeholders, replace with the Figma backgrounds |

## What build.py refuses

External URL other than exitapi.js, exitapi.js not in `<head>`, no `ExitApi.exit()`, self-closing tag, iframe,
missing `ad.orientation` or any `ad.size`, any `data:audio`, licence missing from screen or pop-up, GRATIS, em-dash in visible text,
unresolved `{{placeholder}}`, file types other than png/jpg/svg/woff2, zip over 5 MB.
