# 03 — Quality Evaluation Methods

Implemented in `src/video_runtime/evaluators.py`. Every check returns
`{check, examined, status: pass|fail|not_evaluated, value, threshold, detail}`.
Unassessable properties report NOT_EVALUATED — never an assumed pass.

| Check | Signal | Threshold | Honest limits |
| ----- | ------ | --------- | ------------- |
| resolution | ffprobe | exact match | — |
| frame_count | ffprobe | exact match | container-dependent for VFR |
| character_presence | matte coverage per frame | ≥80% frames with ≥0.2% coverage | needs Blender matte pass |
| character_framing | 10th-pct bbox margin (full_body mode) | ≥1% | close-ups declare `partial` and skip; geometric check cannot judge intent |
| lighting_consistency | max frame-to-frame mean-luma jump | ≤6/255 | catches cuts/jumps, not slow drift |
| object_visibility | near-white cup pixels (HSV S<40,V>200) | ≥40 px in ≥60% frames | tuned to the ceramic cup; other props need new masks |
| object_placement | cup centroid inside expected region | ≥80% resting frames | region is authored per shot, not learned |
| object_follows_hand | cup centroid displacement in held window | ≥4 px | fails when both hand and cup are static (documented) |
| unrelated_preservation | mean abs diff in unmasked region vs base | ≤6/255 | for finishing/diffs, not standalone shots |
| foot_slide | stance-run ankle path length from anim FK | ≤5 cm | needs source anim + rest, not pixels |
| state_continuity | WorldState teleport/holder check | 5 cm | narrative state only; says nothing about pixels |

Cost: all CPU, sub-second per check on 72–96-frame clips (matte read dominates).

Qualification (labelled ANIME-05 footage, see `04`):

- True positives: S2 head-crop on a full-body-intent shot (framing 0.0 FAIL,
  then PASS 0.0125 after revision); A-S1 direct-gen (lighting FAIL 29.5,
  object FAIL 0.0); C1-S2 lost interaction (framing FAIL; cup static would
  fail the follow check when the held window is declared).
- True negatives: B1-S1, R2 push-in, R1 winter, R7 blue rug all PASS the
  applicable checks; S3 close-up reports framing NOT_EVALUATED, not a
  false failure.
- Failure mode observed: presence/framing are NOT_EVALUATED on clips without
  matte passes (most ANIME-05 generative clips) — no matte, no claim.
