# ADR-0006: How assets come out of Figma

Status: Accepted (2026-12-11)

## Decision
- Render with `get_screenshot` `contentsOnly=true`. A plain export flattens symbols onto the section fill (#444 in InGame).
- Export from a page with a transparent background; on a grey page Figma flattens the PNG onto grey.
- `get_screenshot` never renders above the node's own size: for 2x, copy the node to a temporary page and scale the copy x2.
- Background symbols often have the game objects baked in (cups, boxes, arrows): place an instance on a temporary page, hide the object group, export, then delete the temporary page.
- Blend modes do not survive export (the Cups "chadow under cup" is black in mode saturation and became a black ring): redraw such layers in CSS (`mix-blend-mode`).
- Fonts not in Figma or not embeddable (Gotham Pro, Spectral, Gotham Office Narrow) stay as images rendered with Chrome from the node's CSS. Gotham Pro has no Ă, Ș, Ț: those fall back to Gotham Bold/Black; check every diacritic on the render.
- Only button text is live, in an embedded woff2 subset.
- Positions come from Figma numbers; after building, compare against the Figma render (Cups 4c844b7 found a title 34 px high and a wrong logo by doing so).
- Brief or Figma text edits (500 -> 200) are made on a copy before export, never on the client's frame.
