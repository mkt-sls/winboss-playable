# ADR-0002: Google Ads HTML5 bundle rules, enforced by build.py

Status: Accepted (2026-12-11)

## Context
Google Ads (support.google.com/google-ads/answer/9981650 and /12771973) accepts one zip with HTML/CSS/JS/GIF/PNG/JPEG/SVG, at most 5 MB and 512 files, exit only through ExitApi, no inline ending tags. The checks were written into GiftBox `build.py` but not into Cups `build.py`, so they depend on who wrote the build.

## Decision
- One `index.html` at the zip root, every asset inlined as a data URI.
- `<script type="text/javascript" src="https://tpc.googlesyndication.com/pagead/gadgets/html5/api/exitapi.js"></script>` literally in `<head>`; it is the only external URL.
- Every CTA calls `ExitApi.exit()` through one `exit()` function that logs when ExitApi is missing (local preview, Pages link).
- No self-closing tags anywhere, including SVG (`<path ...></path>`). DoubleWheels needed 770 tags rewritten.
- No iframes. Fonts as subset woff2.
- `build.py` fails the build on any of these (see `template/build/build.py`), not a human checklist.
- Before launch: run the zip through the Google Ads HTML5 validator; check the gambling certification for Romania.

## Errors this prevents
- Cups `build.py` has no URL, self-closing or 5 MB check.
- QA blocks (`?debug=1`, `?overlay=1`) that pointed at `_src/` files shipped inside the DoubleWheels page until the build stripped them.
