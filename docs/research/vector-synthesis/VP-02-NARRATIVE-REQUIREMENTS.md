# VP-02 — Narrative requirements

Source: `productions/vp-02/source/source.json`. Frozen export:
`productions/vp-02/narrative.json`.

## 1. Frozen facts

- Book: *Latent* by Ernan Hughes.
- Scene: Patrick's kitchen, pre-dawn rain.
- Characters: Patrick Callaghan and Sheila Murphy.
- Initial state: Patrick alone at the kitchen table; Sheila outside with the dogs.
- Sheila enters with two leads and a paper bag.
- Patrick asks for one ordinary day; Sheila writes a list on an old envelope.
- The pen is handed from Sheila to Patrick and back.
- Sheila fixes the envelope to the fridge under a sheep magnet.
- Final state: the envelope remains on the fridge; Sheila looks away; Patrick laughs once.

## 2. Requirement ledger

| ID | Requirement | Classification | Evidence |
|---|---|---|---|
| R-01 | Source identity and provenance | supported | `source/source.json` |
| R-02 | Patrick present and identifiable | supported | `characters/patrick-front.svg` |
| R-03 | Sheila present and identifiable | supported | `characters/sheila-front.svg` |
| R-04 | Kitchen, pre-dawn rain | supported | `assets/kitchen.svg` |
| R-05 | Table, counter, fridge, window, dog bed | supported | `assets/kitchen.svg` |
| R-06 | Thirteen retained dialogue lines | supported | `audio/dialogue.json` |
| R-07 | Speaker attribution | supported | `audio/dialogue.json` |
| R-08 | Tired hope vs practical guardedness | requires adaptation | gaze, eyebrows, mouth curve, posture |
| R-09 | Sheila enters with leads/bag | supported | s2 walk; bag/leads in set |
| R-10 | Patrick asks for one day | supported | s6–s9 |
| R-11 | Envelope and pen handled | supported | s11 insert + world state |
| R-12 | Pen handoff and return | supported | s11 visible insert |
| R-13 | Envelope fixed to fridge | supported | s12 |
| R-14 | Patrick laughs once; Sheila looks away | requires adaptation | he leans and smiles; she turns away |
| R-15 | Rear-view composition | supported | s3 and s12 |
| R-16 | Backward movement | supported | Patrick 0.6 s step_back in s5 |
| R-17 | 60–90 second runtime | supported | 74.0 s |
| R-18 | True lateral stepping | unsupported | use `restage_cut` |
| R-19 | Lip-sync | unsupported | amplitude mouth only |
| R-20 | Physical collision / 3D orientation | unsupported | 2D layer ordering / discrete views |
| R-21 | Complete-frame generative synthesis | unsupported | not used |

Counts: **15 supported, 2 requires adaptation, 4 unsupported**.

## 3. Omissions

Recorded in `source/source.json`:

- Patrick's interior monologue about the cold mark;
- detailed dog business and room inventory;
- the later canal walk;
- later argument and Northstar plot.

## 4. Evidence rule

A caption or world-state label is not evidence that an interaction occurred.
The pen handoff is evidenced by `clips` / `shots/corrected/s11.mp4`, the
interaction trace and the rendered insert stills. World state alone is not
enough.
