# ADR-0010: Working process and verification before handing over

Status: Accepted (2026-12-11)

## Decision
- Python runs as `python -I script.py </dev/null`; heredoc scripts go to a file in `out/` first (the REPL-with-no-console incident).
- Secrets (`ELEVENLABS_API_KEY`) only in the gitignored `.env`, used at build time, never in the ad.
- Before showing a screen to the owner: call `design-taste-frontend` and `ui-ux-pro-max`, then give a pre-flight table per layout: one accent, one button style, one radius scale, no em-dash, 44 px targets, diacritics, contrast, judged thing in the first screen at 390 and 320 wide.
- Test the flow end to end with a stubbed ExitApi: one tap on the CTA = one exit.
- A fix to one playable is grepped for in all the others the same day, and only after its cause is confirmed.
- A Google Ads message right after upload ("Can't preview this asset") is checked again a few minutes later before anything in the ad is changed. Cups lost its mp3 sounds (171842a) over such a message; the client's refresh a few minutes later showed the preview working.
- Report what was not verified (ExitApi outside Google's container, Google preview, policy).
