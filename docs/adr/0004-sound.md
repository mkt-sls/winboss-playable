# ADR-0004: Sound starts on the first tap, has a mute button, no background music

Status: Accepted (2026-12-11), corrected the same day

## Context
- Google: sound must not start before the user interacts (support.google.com/google-ads/answer/9981650).
- The owner rejected generated background music in DoubleWheels (5518bac, removed in 547aac4).
- The owner found the Cups pop-up fanfare "strange" (saw-like, vibrato); replaced by glass bells (1a85bc5).
- **Correction:** commit 171842a removed the six Mixkit mp3s from Cups because Google Ads showed "Can't preview this asset because this format isn't supported". The owner reports the client refreshed the page a few minutes later and the preview worked. So the mp3s did not block the preview: the message came while Google was still processing the upload. Inlined mp3 (`data:audio/mpeg`) is allowed. InGame (ElevenLabs) and GiftBox (Mixkit) use it and need no change.

## Decision
- Either source is fine: effects synthesised in code (the `SYN` block in `template/build/template.html`, glass-bell pop-up, zero bytes) or short mp3s inlined as data URIs (mono, about 40 KB for five clips, as InGame's `build.py` does). Pick per playable; audio files never sit in the zip as separate files.
- The AudioContext is created on the first tap; the intro is silent. Suspend on `visibilitychange`.
- Unlock on `pointerdown`, `pointerup`, `touchend`, `click` and `keydown`. On a phone a finger's `pointerdown` is not a user gesture (only a mouse `pointerdown` is); the finger counts when it lifts or clicks. `sfx()` drops a sound unless the context is running or a gesture came in the last 400 ms (`template/build/template.html`).
- Sound also when the iPhone is on silent (owner, 2026-12-11: "ar trb sa se auda si cand e pe silentios"). On the first gesture the page sets `navigator.audioSession.type = "playback"` where Safari has it, otherwise plays a looping 10 ms silent wav in an `<audio>` element (iOS only), and starts a 1-sample buffer to wake the context. Only a "suspended" context drops sounds; Safari's "interrupted" state does not. In `template/` and ScratchCard; tested by the owner on a real iPhone, on silent, 2026-12-11.
- No background music.
- 44x44 mute button, fixed top-right of the viewport (safe-area aware), above the pop-up.

## Ads already delivered
Only ScratchCard has the iPhone silent fix. Cards, Cups, DoubleWheels, GiftBox and InGame (and the TikTok DoubleWheels) do not; on an iPhone on silent they are probably mute (reasoned from the code, not tested). All are uploaded and accepted, so they are **not rebuilt** (owner, 2026-12-11). They get the fix only if the client sends feedback or one is rebuilt for another reason.

## Errors this prevents
- ScratchCard on iPhone: no sound at all, and none on silent (36fb17d).
- ScratchCard (2026-12-11): sound started only on `pointerdown`. While the first finger scratched, the context stayed suspended, every scratch sound waited, and all of them played at once when the finger lifted, around the pop-up. Tap games did not show it because their `click` handler unlocks again before the first sound.
- Changing a working ad because of a preview message seen right after upload (see ADR-0010).
