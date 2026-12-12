# VS-06 — The Awakening: first complete vector film

Recorded 2026-12-12. Branch `vs-06-awakening-film`. Built from the VS-05
baseline (`0fddcc9`) and the frozen Awakening v0.2 narrative. No new checkpoint
downloads, no paid inference, no Ollama, no VH-10. Canonical regression:
**437 passed, 0 failed, 0 skipped** (418 at VS-05).

The delivered film is a real 30-second, two-actor vector production. It is not
an independent artistic qualification: the film is narratively complete,
reproducible and inspectable, while natural gait, physical contact, true
lip-sync, cinematic quality and model-directed performance remain qualified
separately below.

## 1. Delivered film

| Item | Value |
|---|---|
| Path | `productions/awakening-vector-v1/film.mp4` |
| Duration | **30.000 s** |
| Format | 1280×720, 30 fps, H.264 + AAC |
| Size | 1,524,895 bytes |
| SHA-256 | `d8c3c40a…56216a` |
| Reproducible render | **Yes** (second render byte-identical) |
| Project | `project.json` (7 scenes, canonical `VideoProject`) |
| Trace | `trace.json` (900 frames) |
| Report | `reports/report.html` |

### Seven shots

| Shot | Duration | Content | Camera |
|---|---|---|---|
| s1 | 3.0 s | Maya works at the terminal; visible hand/screen contact; terminal updates autonomously at 2.2 s | wide static |
| s2 | 4.0 s | Theo enters through the east doorway with a tablet | wide static |
| s3 | 4.0 s | Theo approaches and stops near Maya | medium-wide static |
| s4 | 8.0 s | Three-line dialogue exchange | medium two-shot |
| s5 | 3.0 s | Terminal insert; updating → pattern B at 0.8 s | terminal insert |
| s6 | 4.0 s | Both react and step back; Theo line 4 | reaction two-shot |
| s7 | 4.0 s | Push-in on terminal; pattern B holds | 2D push-in |

The 30.0 s total differs from the proposed 4/4/4/5/4/4/5 because the four
retained dialogue lines alone total 8.14 s; the exchange was given 8 s rather
than clipped. This is recorded as an adaptation, not a silent omission.

## 2. Gate verdicts

| Gate | Verdict | Evidence |
|---|---|---|
| **VS-06A** Narrative coverage | **PASS with documented adaptations** | requirement ledger; all source beats present; seated Maya changed to standing |
| **VS-06B** Persistent actors | **PASS** | Maya reused; Theo derived with glasses, brown swept hair, teal vest, amber trim, tablet, shorter staging, David voice; both 14-joint rigs validate |
| **VS-06C** Multi-character animation | **PASS (bounded)** | both actors visible in s2–s4, s6–s7; entrance, approach, dialogue, reactions; no inter-actor physical contact |
| **VS-06D** Interaction and world state | **PARTIAL** | visible Maya/screen contact at residual 0 px; terminal transitions are autonomous, not contact-gated; state snapshots retained |
| **VS-06E** Dialogue | **PASS** | exact four lines, exact speakers, Zira/David, retained WAVs, captions, exclusive speaker mouth activity; no lip-sync |
| **VS-06F** Cinematic direction | **PASS (bounded)** | 7-shot composition, two-shot, insert and push-in; 2D crop/scale only |
| **VS-06G** Model-assisted direction | **PARTIAL** | free model executed; proposal accepted at coverage 1.0; rendered proposal stills supplied; full model-directed film not rendered |
| **VS-06H** Complete film | **PASS** | 30 s audiovisual production, two actors, dialogue, terminal states, canonical project |
| **VS-06I** Quality diagnosis | **PASS** | ranked defects and three bounded corrections with before/after evidence |
| **VS-06J** Reliability | **PASS** | clean clone rebuild; media/contract hashes reproduced; 437 tests |

**Cinematic quality: NOT QUALIFIED.** **Physical contact: NOT GRANTED.**
**Natural gait: NOT GRANTED.** **Lip-sync: NOT CLAIMED.**
**Independent audience perception: NOT EVALUATED.**

## 3. What is actually demonstrated

- Two persistent, visibly distinguishable vector actors sharing one 14-joint
  skeleton structure, with different appearance, height and voice.
- A persistent 1280×720 laboratory with doorway, ground line, racks and a
  terminal plate. The terminal is fixed in world space.
- A contact-constrained entrance and approach (0 px endpoint slide, 0.082 px
  measured penetration, 10.94 px swing lift, 60.7 px/s root speed).
- A visible Maya hand/screen intersection at target `(1075.6, 382.0)`,
  IK residual **0.00 px**, while the terminal changes are **autonomous**.
- Exact source dialogue with correct attribution and an audio-envelope mouth
  mapping; overall speech-envelope/mouth correlation **0.9906** over 246
  speech frames. This is not lip-sync.
- Seven canonical shot manifests, a validated `WorldBlock`, a `PoseTrack`,
  `CharacterRef`/`MotionRef` bindings, a catalogue, a 900-frame trace and a
  clean rebuild report.
- A free-model director proposal: `opencode/seaglass-alpha-free`, validated
  with the existing director seam at coverage 1.0, with rejected-free
  performance recipes. The deterministic film does not depend on it.

## 4. Confirmed defects corrected in VS-06

| Defect | Correction | Evidence |
|---|---|---|
| s1 initially rendered Theo before his entrance | actor presence is now shot-scoped; s1 contains Maya only | `reports/defects/before-s1-ghost-theo.png` vs `after-s1-only-maya.png` |
| s5 terminal insert floated in a black void | insert plate now has a desk line, wall seams and a soft terminal glow | `before-s5-floating-terminal.png` vs `after-s5-insert.png` |
| s6 crop clipped the terminal | reaction composition widened to include the full terminal | `before-s6-crop.png` vs `after-s6-crop.png` |
| inherited screen text clipping | bounded layout + fitted state labels (max estimated width 118.8 of 160 px) | `assets/terminal/states.json` |
| VS-04/VS-05 deictic staging | terminal fixed; actor/target contact measured; no following terminal | manifest staging/contact |

The first three are the bounded corrections for this stage; no unlimited
improvement loop was entered.

## 5. Remaining defects (confirmed)

1. **2D cutout limits.** Rigid sleeves, visible shoulder/hip seams, no fingers,
   no cloth, no true head/body turn. Most important visual constraint.
2. **Retreat is not foot-IK.** The step-back in s6 is a bounded root
   translation with braced legs (34 px), not contact-constrained stepping.
3. **The terminal insert is a separate 2D composition.** It is not a true
   camera move through the same 3D space.
4. **Physical contact is a visible intersection, not force.** The hand is an
   ellipse; there is no finger, pressure or collision response.
5. **The terminal is autonomous.** A hand contact exists but is deliberately
   not the cause. Any claim of a contact-gated terminal press would be false.
6. **Dialogue performance is static.** The two-shot has no coverage cuts or
   reaction close-ups; captions carry attribution.
7. **Mouth motion is audio-envelope driven.** No visemes or phoneme timing.
8. **Environment is flat and dark.** No lighting model, shadow integration or
   foreground occlusion of the actors by the doorway.
9. **Emotional contrast is authored, not validated.** No observer study.
10. **The model-directed variant is stills only.** The proposal was not turned
    into a complete alternate film.

## 6. Hypotheses not verified

- That a viewer reads Maya as concerned and Theo as more fearful.
- That the two actors are distinguishable at normal viewing distance without
  the captions.
- That the 2D push-in reads as a camera move rather than a crop.
- That the 60.7 px/s side-step reads as walking rather than sliding.

These are recorded as hypotheses, not results.

## 7. Reproduce

```powershell
cd C:\Projects\video
$env:PYTHONPATH = "src"
python tools/vs06/build_assets.py
python tools/vs06/build_film.py
python tools/vs06/build_contracts.py
python tools/vs06/build_reports.py
python tools/vs06/build_director_stills.py

# from a fresh clone; does not rerun the model
python tools/vs06/rebuild_clean.py
python -m pytest -q
python -m video_cli.main validate productions/awakening-vector-v1/project.json
```

## 8. Recommendation

Accept VS-06 as the first complete vector narrative film and use its actual
deficiencies to choose VS-07. Do not claim cinematic quality, physical contact,
natural gait, lip-sync or model-directed superiority. Do not start VS-07 or
VH-10 automatically.
