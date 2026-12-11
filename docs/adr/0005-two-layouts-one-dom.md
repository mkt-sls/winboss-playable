# ADR-0005: Portrait and landscape in one DOM, stage scaled to fit

Status: Accepted (2026-12-11)

## Decision
- Portrait = the Figma mobile frame at 2x (e.g. 375x640 -> 750x1280); landscape = the Figma desktop frame at 1x (1920x1080). `body.P` / `body.L` picked by `innerWidth > innerHeight`.
- `#stage` is contained in the viewport with `scale(min(w/sw, h/sh))`; the letterbox shows a blurred copy of the art and the stage edge fades into it.
- If the portrait bars read as two dark bands on tall phones, use the art's own edge colours with no blur (Cups 026ec52).
- The pop-up sits **outside** `#stage`, `position:fixed`, scaled by stage scale x pop-up scale and kept inside the game frame.
- In landscape over busy layers use `filter: blur` on the layers, not `backdrop-filter` (it mirrored the title into the DoubleWheels pop-up in Chrome).

## Errors this prevents
- Pop-up inside `#stage` (overflow hidden) lost its gold border and corners on iPhone (7259722); scaled to the viewport it spilled into the side bands (02c2354).
- Landscape text too small: on 844x390 the stage is x0.36, a 36 px Figma title becomes 13 px. Enlarge logo and title in landscape (Cards).

## Check sizes
390x844, 320x568, 844x390, 480x320, 1920x1080. Measure with Playwright after transitions end. A headless `chrome --screenshot` with `--virtual-time-budget` caught the pop-up mid-transition and looked clipped: that is not evidence.
