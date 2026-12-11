# Architecture decisions

Read these before starting a new playable from a brief and a Figma link. Start from `template/` and its checklist (`template/README.md`).

| ADR | Decision | Status |
|---|---|---|
| [0001](0001-one-folder-one-branch-per-playable.md) | One folder, one branch, one worktree per playable; branch from fresh main | Accepted |
| [0002](0002-google-ads-html5-bundle-rules.md) | Google Ads bundle rules, enforced by build.py | Accepted |
| [0003](0003-ad-orientation-and-ad-size.md) | One `ad.orientation` tag as the client specifies, never `ad.size` | Accepted, applies to new ads |
| [0004](0004-sound.md) | Sound from code or inlined mp3, first tap, mute button, no music | Accepted (corrected) |
| [0005](0005-two-layouts-one-dom.md) | Portrait 2x mobile + landscape desktop in one DOM; pop-up outside the stage | Accepted |
| [0006](0006-figma-asset-extraction.md) | How assets come out of Figma | Accepted |
| [0007](0007-copy-offer-brand-legal.md) | Offer Txt V6, CTA, GRATUITE, licence, logo | Accepted |
| [0008](0008-interaction-and-animation.md) | Always win, 44 px targets, outline hit areas, animation traps | Accepted |
| [0009](0009-delivery-zip-naming.md) | Zip named from the ticket by build.py | Accepted |
| [0010](0010-process-and-verification.md) | Process and checks before handing over | Accepted |
| [0011](0011-tiktok-version.md) | TikTok DoubleWheels and its Google conversion | Accepted |
