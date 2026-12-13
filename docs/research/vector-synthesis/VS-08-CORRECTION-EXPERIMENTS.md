# VS-08 — Correction experiments

Source: `productions/awakening-hybrid-v2/corrections.json`.

## A — Retreat/support phase

- Finding F-03; target component motion.
- Original: 34 px root translation, braced legs, no planted-foot constraint.
- Attempted: reverse contact step.
- Result: **REJECTED**. The existing pipeline has no reverse support-phase
  controller; silently relabeling root translation would be false.
- Retained limitation: `retreat.json`; no natural-gait claim.

## B — Actor-ground integration

- Finding F-02; component compositing.
- Original: one root-centred shadow ellipse.
- Correction: two foot-relative ellipses from `foot_ankle` positions, blurred,
  composited before actors.
- Result: **APPLIED**. Foot centres drive shadow positions; measured offset
  removed by construction. This is an authored 2D shadow, not physical light.
- No actor asset changed.

## C — Foreground desk occlusion

- Finding F-04; component compositing.
- Original H4 mask excluded the desk front to protect the terminal hand.
- Correction: Blender desk-front mask added; mask top at y=519.5; hand target
  y=382, clearance **137.5 px**.
- Result: **APPLIED**. Maya's lower body now occludes behind the desk edge;
  terminal and hand remain visible.
- Mask: `assets/blender/lab-foreground-mask-v2-2560.png`.

## Rejected shoulder-cap attempt

- Finding F-01; target rig/artwork.
- Attempt: circles/panels at shoulders.
- Result: **REJECTED** as new visible artifacts (dark balls/pauldrons). Original
  retained. Evidence: `diagnostics/evidence/rejected-shoulder-cap.png`.

## Negative correction

- Global image shift fixes ground alignment but moves terminal text/anchors and
  misaligns the mask.
- Verifier: **REJECTED** (benchmark H-09).

## Budget

Three production correction experiments (A, B, C) plus one rejected shoulder
follow-up and one synthetic negative correction. No unrestricted loop.
