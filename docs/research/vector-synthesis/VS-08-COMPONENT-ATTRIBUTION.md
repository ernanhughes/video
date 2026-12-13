# VS-08 — Component attribution

## 1. Deterministic findings

| Finding | Symptom | Attribution | Evidence | Confidence |
|---|---|---|---|---|
| F-01 | shoulder seam | rig/artwork | native close-up 13.0 s | confirmed visual; component boundary ambiguous |
| F-02 | shadow offset 12.8 px | compositing | root vs foot centre at s6 22.5 s | confirmed measurement |
| F-03 | 34 px root retreat | motion | motion spec | confirmed |
| F-04 | desk-front excluded | compositing | mask manifest | confirmed |

F-01's rig/artwork boundary is genuinely ambiguous: the seam is a drawn cutout
joint and also an artwork boundary. The model chose artwork; the report retains
both.

## 2. Model-assisted attribution

`opencode/mimo-v2.6-flash-free`, one call, 94.88 s.

| Symptom | Model primary | Expected | Strict |
|---|---|---|---|
| S1 shadow | rig | compositing | incorrect; compositing listed as alternative |
| S2 seam | artwork | rig/artwork | acceptable for artwork |
| S3 retreat | motion | motion | correct |

Strict primary accuracy **1/3**. Including accepted alternatives, all three
symptoms have the expected component somewhere in the response, but the model's
primary cause is wrong for the shadow and it proposes a texture/UV correction
incompatible with the cutout pipeline for the seam.

## 3. Attribution conclusion

- Deterministic attribution is stronger than the model for F-02/F-03.
- The model is useful for alternative hypotheses and verification prompts, not
  for autonomous acceptance.
- No correction was accepted based on model attribution alone.

## 4. Uncertainty

The model was given measurements and a component list, not images. Visual
observation was not run. The small prompt set is not a generalisation study.
