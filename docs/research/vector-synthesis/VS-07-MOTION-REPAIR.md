# VS-07 — Motion repair: retreat

## 1. Requirement

The shot-six retreat previously used a 34 px root translation with braced legs.
VS-07 was asked to measure an improvement or state the exact limitation.

## 2. Result

H4 retains the braced root retreat. It does **not** implement a reverse
contact-constrained gait.

`retreat.json` records:

- displacement: 34 px;
- duration: 1.0 s;
- planted-foot constraint: false;
- foot-slide/penetration: not measured;
- status: **PARTIAL**.

The braced pose is visually more legible than a pure slide, but it is still not
foot IK. No natural-gait claim is made.

## 3. Why not claim a repair

The existing 2D gait is a forward contact-stepping controller. A reverse gait
requires mirrored support phases and a contact solver for the retreat; this was
not implemented in the bounded VS-07 production experiment. Silently
relabelling the braced translation as contact stepping would be false.

## 4. Consequence

VS-08 or a focused motion stage should implement reverse contact stepping or a
proper short-step support phase. The current film remains honest about the
limitation.
