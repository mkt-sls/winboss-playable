# ADR-0009: Delivery zip name comes from the client's ticket and is written by build.py

Status: Accepted (2026-12-11), ticket numbers partly open

## Context
Zips were renamed by hand after the build, so a rebuild brought the old name back (Cups 6a72db2). On 2026-12-11 the repo had: a hand-renamed `32583 - ... 2 Wheels.zip` untracked in the main root (byte-identical to `winboss-playable-google-ads.zip`), an uncommitted rename to `32586 - ... GiftBox.zip` in the GiftBox worktree, and `winboss-*-google-playable.zip` names elsewhere.

## Decision
- Name: `<ticket> - [Winboss][HTML5][Ads] - <Name>.zip`, set in `ZIP_NAME` in `build.py`. Never rename by hand.
- DoubleWheels fixed on 2026-12-11: `build_google_ads.py` writes `google-ads-doublewheels/32583 - [Winboss][HTML5][Ads] - 2 Wheels.zip` (same index.html as the hand-renamed copy).
- Known tickets: 32583 2 Wheels, 32584 InGame, 32585 Cups, 32586 GiftBox. Cards: sent by the owner to the Cards worktree (19439 is the LP ticket, not the ad).
- The zip sits next to `index.html` in `google-ads-<name>/`, never in the repo root.
- Ask for the ticket number with the brief.
