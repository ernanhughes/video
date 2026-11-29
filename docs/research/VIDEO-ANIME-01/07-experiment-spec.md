# 07 — Controlled Experiment Spec (ANIME-01 café scene)

## Scene (fixed narrative intent for all arms)

**"Aria enters a café, sits, picks up a cup, looks out the window, says one line."**
Duration 8–10 s, 720p, 24–30 fps. One persistent anime character (Aria), one interior (café: table, chair, cup, window, door), one line of dialogue (~5 s audio). Same intent text, same duration target, same character reference image where the method allows it.

Beats: (1) enter 0–2 s, (2) sit 2–4 s, (3) pick up cup 4–6 s, (4) look out window + speak 6–9 s.

## Arms

| Arm | Method | Concrete path |
| --- | ------ | ------------- |
| A — Baseline | Direct image-to-video / text-to-video generation | Best-available local or budgeted hosted generator; character reference image + prompt. No rig. Clips treated as `generated` layers |
| B — Puppet | Persistent rigged character + deterministic render | VRoid Aria → Blender rig (or VRM→Blender), Mixamo walk/sit + hand-tuned sit/reach, EEVEE café set, scripted camera. Headless `blender -b` |
| C — Hybrid | B base + generative finish | B's render + depth/pose passes → single pose/depth-guided video-to-video pass at 720p, one checkpoint, fixed seed |

## Held-out revisions (run after initial build, same for all arms)

1. Change costume (casual → winter). 2. Change camera (static → slow dolly). 3. Slow action timing 20%. 4. Replace cup with book (+ pick-up interaction). 5. Change dialogue line. 6. Reuse Aria in a different environment (street, 3 s).

Locality expectation: B/C should re-render ≤ affected shots; A is expected to regenerate whole clips.

## Metrics (every arm × every revision)

- **Identity consistency:** face/costume embedding distance across shots (e.g. CLIP/DINOv2 cosine) + human 5-point.
- **Temporal coherence:** pose jitter / flicker (optical-flow warping error or VLM rubric) + human 5-point.
- **Motion plausibility:** foot-slide/contact, sit/reach believability (human 5-point; MediaPipe joint-velocity sanity).
- **Instruction adherence:** beats present? (binary per beat) + VLM checklist.
- **Object/narrative continuity:** prop/costume/presence validator pass rate (deterministic, from `05`).
- **Revision locality:** % of shots re-rendered, wall time to apply revision.
- **Cost:** wall time, peak VRAM, out-of-pocket $ (0 for local; metered for hosted).
- **Preference:** blind human A/B + VLM pairwise (feeds R3 corpus).

## Acceptance criteria (set before running)

- B wins on identity + continuity + locality; A may win on raw beauty/motion fluidity — hybrid C must beat B on blind beauty **without** losing >10% identity/continuity vs B, within 2× B's time and 12 GB VRAM, or C is rejected for local production.
- Any arm that cannot complete 720p ≤10 s on the 2060 within budget fails qualification regardless of quality.
- Evaluator agreement (human–human, human–VLM) reported; if VLM–human κ < 0.4, VLM scores are advisory only.

## Smallest falsifying test first (ANIME-02 gate, before full A/B/C)

**One character, one motion, one render:** import VRoid Aria to Blender, apply one Mixamo walk (2 s), EEVEE 720p headless render, FFmpeg probe + Remotion composite of the clip as a `video` layer, validate + show. Success = headless render completes, clip validates, revision (swap costume color) re-renders only that shot. Failure (import breaks, rig unusable, VRAM/time blowout) falsifies "Blender path is cheap on this box" and stops B/C investment. Cost: <1 day, <2 GB installs, $0.
