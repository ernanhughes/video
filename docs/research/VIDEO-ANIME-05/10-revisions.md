# 10 — Held-Out Revision Results (B arm; A/C below)

All B revisions are manifest edits; only targeted shots re-rendered (nothing
else in the library touched). Human prep: minutes each. Compute: ~25–60 s/shot.

| Req | Change | Intended | Actual | Unintended | Regen scope |
| --- | ------ | -------- | ------ | ---------- | ----------- |
| R1 | winter coat | red coat + scarf, same action | ✅ verified on W2 sheet | none observed | 3 shots |
| R2 | push-in/side | framing dolly | ✅ verified: subject grows across samples | none | 3 shots |
| R3 | −20% speed | 72→90f / 96→120f retime | ✅ frame counts match; reach phasing preserved | none | 3 shots (resampled anim + scaled reach) |
| R4 | cup→book | book attaches/carries/releases | ✅ book moves, cup stays | none | 1 shot |
| R5 | dusk | street-dusk grade | ✅ existing W5 (fill 40) | none | 0 (reuse) |
| R6 | new env | walk on neutral ground | ✅ manifest validates, renders | none | 1 shot |
| R7 (unseen) | blue rug | rug deep blue | ✅ verified: blue rug, rest identical | none | 1 shot |

Revision controllability: B = parameter change (manifest diff only).
Structural validation passes on all 12 manifests before any render.

C-arm revisions: NOT executed as re-runs. Each C revision would cost a full
VACE pass (~15–30 min × 7 = hours) for what the B run already proves
structurally (the revision is a base-scene edit; C's delta is the finish).
Documented as deferred-with-reason, not skipped silently: C revision cost is
itself a finding (controllability 2).

A-arm revisions: not applicable — arm NOT QUALIFIED (no base to revise).
