# VP-01 — Performance

## 1. Dialogue production

Fifteen source lines were synthesised offline with Windows SAPI:

- Julia Chen: Microsoft Zira Desktop, rate 1;
- Victor Volker: Microsoft David Desktop, rate 0.

Each WAV has 0.15 s lead and tail silence and is normalised to 44.1 kHz mono
16-bit. Exact text, speaker, voice, duration and SHA-256 are in
`productions/vp-01/audio/dialogue.json`.

Total speech duration: approximately 61.5 s. The film is 82.0 s; the remainder
is entrance, pauses, reactions and exit.

## 2. Speaker attribution

All 15 lines pass the deterministic speaker/mouth check:

- the active line belongs to the speaker;
- the other actor has no active line;
- the speaker’s amplitude mouth is open at the line midpoint.

Result: **15/15**.

Only the correct actor’s mouth is driven by the active line. This is amplitude
mouth activity, not lip-sync. Rendered evidence:
`diagnostics/evidence/mouth-d01.png` (Volker speaking, Julia still),
`mouth-d02.png` (Julia speaking, Volker still) and `mouth-d07.png` (Julia
speaking, Volker still).

## 3. Observable performance

The authored performance uses existing channels:

- gaze offset toward the other actor;
- head and torso rotation;
- small right-arm gestures for Julia;
- still arms and minimal movement for Volker;
- eyebrow expression (neutral, concerned, tense);
- amplitude mouth;
- contact-constrained walk and stop.

Intended emotional progression:

- Volker: controlled inquiry → confirmation → instruction;
- Julia: professional precision → concern → recognition of complicity.

These are authored intentions. No observer has assessed whether they read as
intended. Perceived emotion is **NOT_EVALUATED**.

## 4. Motion

`diagnostics/motion-traces.json` records the contact-constrained walks:

- s1 Julia and Volker: max slide ~0 px, max penetration 0.074 px;
- s11 Volker: max slide ~0 px, max penetration 0 px;
- root speed s1: ~79.9 px/s; s11: ~173.2 px/s.

The s11 walk is faster to clear the frame before the closing cut. This is a
contact-constrained forward walk, not reverse stepping.

## 5. Corrections affecting performance

- F-01: close-up crop shifted so the listener’s face no longer intrudes.
- F-02: walking shadow now follows the planted support foot.
- F-03: final exit completes before the cut to Julia.

None of these changed dialogue, speaker attribution or actor identity.

## 6. Limits

- No true lip-sync.
- No deformable face or independent fingers.
- No cloth/hair simulation.
- No full 3D orientation or back view.
- No human assessment.
