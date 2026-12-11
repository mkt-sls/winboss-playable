# ADR-0007: Copy, offer, brand and legal content

Status: Accepted (2026-12-11)

## Decision
- Offer in the pop-up: Figma Offers page "Txt V6" (41:498): **200 ROTIRI FĂRĂ DEPUNERE + 2 MIN. ROTIRI & 25 RON FREEBET** (`template/build/assets/offer.png`, 1123x389 at 2x). LP frames that say 500 become 200.
- CTA: **REVENDICĂ BONUSUL**, one gold button style, calls `ExitApi.exit()`. No close button on the pop-up.
- Google copy says **GRATUITE**, never GRATIS (TikTok DoubleWheels keeps GRATIS).
- Licence **L1213823W001269, 18+, Joacă responsabil** on the game screen and in the pop-up.
- Logo: the serif WinBoss logo (`template/build/assets/logo.png`), not a page-specific logo such as Cards' `01a_logo` (owner, 2026-12-11).
- What an ad cannot do is dropped: LP email field, Google sign-in, "Conectare" header button.
- Romanian diacritics with comma below (Ș Ț), checked on every render; leave line spacing so the comma under Ș never touches the breve on Ă (InGame fc4e80a).
- No em-dash in visible text.
- Accepted risk on record: GiftBox keeps the LP's woman in the background, which Google may flag (owner, 2026-12-11).
