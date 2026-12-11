# ADR-0003: Orientation meta tags

Status: OPEN, needs the owner's decision

## Context
Two decisions on record contradict each other:
- main (all four Google builds): `ad.orientation` portrait,landscape **and** `ad.size` 320x480. The README says Google's "missing a primary .HTML file" error looks for `ad.size`. That claim is not linked to a Google page line and was not reproduced.
- branch `design-mkt-1/double-wheels` commit d000edc: drop `ad.size`, keep only `ad.orientation`, "as in the client spec". Never merged; Cards (in progress) still writes both.

## Decision (until the owner picks)
- `ad.orientation content="portrait,landscape"` always.
- `ad.size` behind the `AD_SIZE` flag in `template/build/build.py`, default False (the client spec).
- Portrait-only or landscape-only variants are separate zips when the client asks (DoubleWheels 32583 had three).

## Question for the owner
Does the client spec (orientation only) apply to every ad? If yes, rebuild InGame, Cups, GiftBox, DoubleWheels and Cards without `ad.size`.
