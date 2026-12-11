# ADR-0004: Sound is synthesised in code, starts on the first tap, has a mute button

Status: Accepted (2026-12-11), one follow-up open

## Context
- Cups with six Mixkit mp3s inlined as `data:audio/mpeg`: Google Ads showed "Can't preview this asset because this format isn't supported". Removing them was the fix (171842a). The cause was found by elimination, not confirmed by Google.
- The owner rejected generated background music in DoubleWheels (5518bac, removed in 547aac4).
- The owner found the Cups pop-up fanfare "strange" (saw-like, vibrato); replaced by glass bells (1a85bc5).
- Google: sound must not start before the user interacts.

## Decision
- No audio files and no `data:audio` in the ad. Effects come from the `SYN` block (WebAudio, sample by sample) in `template/build/template.html`, which is the source of truth (glass-bell pop-up version).
- The AudioContext is created on the first `pointerdown`; the intro is silent. Suspend on `visibilitychange`.
- No background music.
- 44x44 mute button, fixed top-right of the viewport (safe-area aware), above the pop-up.
- `build.py` fails if `data:audio` is present.

## Open
- InGame (5 ElevenLabs mp3) and GiftBox (5 Mixkit mp3) on main still inline `data:audio/mpeg`, the same pattern that broke the Cups preview. Not known whether they preview in Google Ads.
- Cards (`google-ads-cards/`, merged in PR #14) still has the old buzzy pop-up fanfare, not the glass bells.
