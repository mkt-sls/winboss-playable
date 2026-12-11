# ADR-0003: Orientation meta tag, as the client specifies it

Status: Accepted (2026-12-11, client spec given by the owner: "clientul vrea asa mereu")

## Client spec (verbatim, applies to every ad)
- Maximum size of 5MB.
- Orientation specified in HTML:
  - Portrait. Recommended: `<meta name="ad.orientation" content="portrait">`. Also acceptable: `<meta name="ad.size" content="width=320,height=480">`.
  - Landscape. Recommended: `<meta name="ad.orientation" content="landscape">`. Also acceptable: `<meta name="ad.size" content="width=480,height=320">`.
  - Portrait and Landscape: `<meta name="ad.orientation" content="portrait,landscape">`.

## Decision
- Exactly one orientation tag, the recommended `ad.orientation` form. Never `ad.size`.
- An ad that adapts to both (all ours so far): `<meta name="ad.orientation" content="portrait,landscape">` and nothing else.
- A portrait-only or landscape-only variant (DoubleWheels 32583 had both) gets `portrait` or `landscape`.
- `template/build/build.py` writes the tag from `ORIENTATION` and fails if `ad.size` or a second orientation tag appears.

## Why `ad.size` 320x480 was wrong on our ads
`ad.size` 320x480 is the client's "portrait" tag. Our ads play in both orientations, so the tag told Google something different from what the ad does. It was added on the claim that Google's "missing a primary .HTML file" error looks for `ad.size`; that claim was never linked to a source or reproduced.

## Still to do
On 2026-12-11 InGame, Cups, GiftBox, DoubleWheels and Cards on main all carry `ad.size` 320x480 next to `ad.orientation`. Branch `design-mkt-1/double-wheels` (d000edc) removed it for three of them but is cut from an old main and is not merged.
