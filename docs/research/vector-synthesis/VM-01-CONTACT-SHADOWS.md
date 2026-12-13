# VM-01 — Contact shadows

## 1. The defect in the prior correction

VP-01's support-foot correction placed the shadow at the planted-foot anchor.
That fixed the anchor position but did not establish continuity across support
switches. The shadow jumped from one foot to the other in a single frame.

Measured on the VP-01 s1 walk:

| Actor | Original max jump | Original mean jump |
|---|---:|---:|
| Julia | 230.5 px | 7.2 px |
| Volker | 259.3 px | 8.4 px |

Support switches occur at frames 27, 54 and 81.

## 2. Dual contact contributions

VM-01 renders two contact contributions, one per foot:

- support contribution: alpha 100;
- swing contribution: alpha 35;
- alpha crossfades over roughly six frames at a support switch;
- both ellipses are blurred and composited under the actor.

This is an authored continuity aid, not physical light transport.

Result:

| Actor | Dual max jump | Dual mean jump |
|---|---:|---:|
| Julia | 36.4 px | 3.5 px |
| Volker | 40.9 px | 3.8 px |

The maximum discontinuity is reduced by approximately 84–85%.

## 3. Evidence

- `clips/corridor-shadow-original.mp4`
- `clips/corridor-shadow-dual.mp4`
- `reports/contact-shadow-comparison.png`
- `contact-shadow.json`

## 4. Limits

- The dual shadow is an artistic continuity aid, not a lighting simulation.
- It does not model occlusion, penumbra, multiple lights or contact geometry.
- The original VP-01 support-shadow correction remains retained and is not
  overwritten.
- The dual-shadow clip is not forced into the revised complete film; the
  revised film selects the orientation and restaging changes only.
