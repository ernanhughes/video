# 06 — Controlled Revision Workflow (demonstrated)

Issue: B1-S2 head cropped on a shot specified as full-body framing
(detected by `character_framing` FAIL 0.0; visually confirmed).

## Workflow (as specified)

1. Inspect: evaluator run over the existing render + matte pass.
2. Identify: framing defect, not a content defect.
3. Propose: one camera change (pull back 1.1 m, raise 0.15 m, lens unchanged).
4. Validate: manifest validates; only camera + mask pass differ.
5. Preview: bounded render, 96f/1280×720 (~57 s).
6. Compare: deterministic checks before/after.
7. Record: metrics + sheets in this dossier.
8. Approve: presented here; subjective acceptance remains human.

## Measured outcome

| Property | Before | After |
| -------- | ------ | ----- |
| character_framing | FAIL 0.0 | **PASS 0.0125** |
| character_presence | PASS 1.0 | PASS 1.0 |
| object_visibility (cup) | PASS 1.0 | PASS 1.0 |
| lighting_consistency | PASS 0.12 | PASS 0.14 |

Head is visible in all sampled frames (sheet: `evidence/rev-framing-after.png`).

## Locality and rollback

- Original manifest `shot_b1_w2.json` sha `21e3da52…` unchanged; original
  render sha `d9eb52b9…` unchanged. Shared assets unchanged
  (aria anim `9aaa94f2…`, rest `dde2d95f…`, Kenney desk `0164fe82…`).
- The revision lives in its own manifest (`shot_b1rev_w2_framing.json`) and
  work dir. Rollback = keep using the original; nothing to undo.
- Attempt budget: 1 of 3 used. No unrelated scene was touched.

## Scope honesty

This is a camera-parameter revision. Revisions that require new code (e.g.
R7's material override) are a different class and must be counted as
implementation work, not manifest edits (`13-limitations.md`).
