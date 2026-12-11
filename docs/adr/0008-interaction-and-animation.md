# ADR-0008: Interaction and animation rules

Status: Accepted (2026-12-11)

## Decision
- The player always wins; the result is fixed in code (InGame pays one line per spin, Cards deals gold, 100, gold, gold). A state machine (`play` -> `won`) ignores taps after the win.
- Every tap target is at least 44 px at 480x320 through an invisible `::after` rim.
- When targets overlap, the hit area follows the drawn outline (Cups `cup_hit_poly.py`), not the PNG box: a tap on the middle cup lifted its neighbour (701b7b6).
- Never drive the same `transform` from a keyframe animation and a transition: the Cards flip jumped open in 33 ms. Idle motion goes on the parent, the flip on the child.
- Clear every "busy" class when its action ends, not when the next one starts (InGame spin button kept turning, 4f638c7).
- Hidden things must stay hidden during the whole animation (Cups ball showed under a resting cup, 0fd41f5).
- `text-box-trim` or tight boxes clip round glyphs; pad 0.1em with an equal negative margin (Cups f298b98).
- Drag games (ScratchCard): the drag surface has `touch-action:none` so the finger is not taken as a scroll; offer a button that finishes the action for the player ("Răzuiește automat"); the win comes from coverage (55% of the area), never from one exact spot.
- Honour `prefers-reduced-motion`. No idle hint text unless the brief asks (InGame c4c5afa removed one).
