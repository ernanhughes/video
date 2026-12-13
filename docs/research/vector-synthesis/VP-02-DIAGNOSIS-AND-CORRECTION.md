# VP-02 — Diagnosis and correction

## 1. Deterministic checks

- 13/13 speaker/mouth checks pass.
- 13 dialogue lines retained in source order.
- Runtime 74.0 s.
- Object transitions: 5.
- Final envelope surface: fridge.
- Final pen holder: Sheila.
- Views: 6/6 rigs valid.
- No generative model used.

Evidence: `diagnostics/summary.json`, `diagnostics/performance.json`,
`diagnostics/motion-traces.json`, `protected-checks.json`.

## 2. F-01 — pen/envelope insert

**Symptom:** the pen read as a long line crossing the envelope; the hands were
small and the handoff was hard to follow.

**Correction:**

- stylized hand palm width 76 → 99 px;
- pen length 140 → 100 px;
- handoff separation 540 → 240 px;
- pen rendered as a short diagonal object held at the hand;
- both hands enter the same close-up area for the transfer.

**Evidence:** `reports/initial-s11.png`, `reports/corrected-s11.png`,
`shots/initial/s11.mp4`, `shots/corrected/s11.mp4`.

**Limit:** this is a visible close-up prop animation, not full-body hand IK or
physical contact.

## 3. F-02 — fridge over-shoulder

**Symptom:** Patrick's rear foreground occupied half the frame and Sheila/the
fridge action were visually subordinate.

**Correction:**

- foreground scale 1.70 → 1.35;
- camera zoom 1.70 → 1.55;
- foreground repositioned so Sheila and the fridge remain the subject.

**Evidence:** `reports/initial-s12.png`, `reports/corrected-s12.png`.

## 4. Candidate retention

| Candidate | File | SHA-256 |
|---|---|---|
| Initial | `film-initial.mp4` | `8d13ca2d…f648ae39` |
| Corrected | `film-corrected.mp4` | `4a785300…0088ae5` |

Only s11 and s12 were rerendered; all other shots were reused.

## 5. Protected information

The corrections did not change dialogue, speaker attribution, object state,
actor identity, narrative order or runtime.

## 6. Limits

- The insert hand shapes are stylized and geometric.
- The corrected fridge shot still uses a large rear foreground; it is a
  composition choice, not a solved 3D over-shoulder system.
- No human observer has assessed whether the corrections improve the
  experience.
