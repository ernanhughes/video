# VH-06 — Photometric integration (feather vs seamless vs lighting-match)

Same placement (R1), three blends, cropped comparison retained in evidence:

- **feather (alpha + 2px edge)**: exact source pixels preserved; faint
  rectangular edge visible on close inspection. Identity: exact.
- **seamlessClone (Poisson)**: edges disappear; tones shift toward
  surroundings (emblem flattened, slightly washed). Identity: altered.
- **lighting-match (mean/std transfer) + feather**: middle ground;
  dims the emblem toward the darker surround.

No winner on all axes: exactness (feather) vs integration (seamless) is a
real tradeoff, measured not asserted. Production default stays feather
(identity first); seamless is the documented alternative when edges
dominate. R5 double-emblem shows the harder limit: compositing over an
unremoved generated feature is broken regardless of blend — removal must
come first (WP-F), and removal is incomplete (Telea remnant), so R5 is
excluded from production with reasons recorded.
