# VS-06A — Production diagnosis

Source: `productions/awakening-vector-v1a/defects.json`. The accepted film was
watched across all seven shots and compared with the original and vector
comparisons. No quality was inferred from successful encoding.

## 1. Ranked defects

| Rank | Defect | Shot/interval | Component | Correction in VS-06A |
|---|---|---|---|---|
| 1 | Static dialogue; weak speaker/listener emphasis | s4 11–19 s | direction | V2/V5 speaker close-ups, listener reactions, returns |
| 2 | Character/rig cutout rigidity; seams; no fingers | all | artwork/rig | not claimed; remains open |
| 3 | Flat/dark environment; weak depth | all wide | art/compositing | V4/V5 grade, bloom, glow, vignette |
| 4 | Retreat is root translation with braced legs; feet can slide | s6 22.1–23.0 s | motion/performance | V3 braced alternating step; still bounded, disclosed |
| 5 | Terminal insert is a separate 2D plate | s5 19–22 s | direction/art | V4 insert treatment; still 2D |
| 6 | Contact is visible but terminal is autonomous | s1 | narrative/interaction | preserved; contact frames 29–38, change frame 66 |
| 7 | Mouth is envelope-driven, not lip-sync | dialogue | performance/audio | retained; disclosed |
| 8 | Captions carry attribution; reactions subtle | s4/s6 | performance/direction | V2 cuts + V3 listening/gaze gestures |
| 9 | Model motion warnings | proposal | director/compiler | typed actions; 5/5 resolved |
| 10 | Uncorrected VS-06 full film not retained | historical | process | VS-06A retains V1–V6; missing film not reconstructed |

## 2. Confirmed causes

- s4/s6 static direction: one camera setup per scene in VS-06.
- retreat: no reverse contact gait; bounded root motion is explicit in code.
- flat environment: vector plate with no lighting model; VS-06A only
  compositing/grade.
- model warnings: proposal motion values were not translated into
  `ActionDirective`; not a model failure.
- cutout stiffness: representation limit, not a rendering bug.

## 3. Hypotheses not established

- That V2's coverage is perceptually better rather than just more cuts.
- That V3's acting differences are legible at normal viewing distance.
- That V4's grade improves attractiveness rather than just changing contrast.
- That V6 is better or worse than deterministic direction.
- That any viewer prefers one candidate.

## 4. Evidence-retention correction

The VS-06 uncorrected full film is permanently missing; only defect stills
remain. VS-06A does **not** claim to reconstruct it. Every new candidate keeps
its complete film, candidate hash, source strategy, trace/specification and
comparison. The historical gap is recorded in `defects.json` as D-09.

## 5. Bounded corrections and isolation

The candidates isolate one component each:

- **V2**: direction only; accepted footage/audio reused.
- **V3**: performance only; baseline camera framing/scale retained.
- **V4**: art/compositing only; baseline motion/framing retained.
- **V5**: combined direction + performance + art.
- **V6**: retained model proposal only; no authored art/direction changes.

V2/V4/V5 use 2D crop/scale. Their close-ups are softer than a native
high-resolution render; this is a known limitation, not a hidden claim.
