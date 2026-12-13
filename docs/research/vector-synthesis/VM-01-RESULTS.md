# VM-01 — Multi-view actors and direction-aware performance

Recorded 2026-12-13. Branch `vm-01-performance-orientation`. Specialist
upgrade built on the accepted Awakening and Corridor productions.

**Selected revised film:** `productions/vm-01/film-revised.mp4`  
SHA-256 `94a5805d…0eeb96`, 82.0 s, 1280×720, 30 fps, 3,633,699 bytes.

The original VP-01 film remains unchanged:
`productions/vp-01/film-corrected.mp4`, SHA-256
`7ce83c0c…b67b95`.

## 1. What was delivered

- A scene-batched FFmpeg renderer repair. The previously blocked 17-scene
  VP-01 panel animatic now renders with audio.
- Eight persistent 2D actor views for Volker and Julia: front,
  three-quarter, rear-three-quarter and rear.
- A genuine rear-view over-the-shoulder composition using Julia's back in the
  foreground and Volker facing camera.
- A direction-aware backward step in the existing gait solver.
- A revised Awakening retreat: 33.024 px against a 34 px target, 0.976 px
  endpoint error within a 1.0 px tolerance, zero planted-foot slide, and a
  0.9 s main support interval. Awakening F-03 is closed within its geometric
  scope; naturalness remains NOT_EVALUATED.
- A cut-based restaged Corridor two-shot with a measured increase in
  body-edge separation.
- Dual contact-shadow contributions that reduce support-switch jumps from
  230/259 px to 36/41 px.
- Extended facial channels: eye openness, eyebrow height, eyebrow tilt and
  mouth curve, plus three matched Julia performance clips.
- A rejected shoulder-gusset experiment retained as evidence.
- Director capability exposure for `set_view`, `step_back` and
  `restage_cut`, with invalid combinations rejected. `step_lateral` is
  explicitly unsupported and is not advertised as physical movement.
- A revised complete Corridor film retaining the original.

## 2. Gate verdicts

| Gate | Verdict | Basis |
|---|---|---|
| **VM-01A Compiler repair** | **PASS** | 17-scene panel animatic rendered with audio; byte-identical rebuild |
| **VM-01B Persistent multi-view identity** | **PASS** | 8 views, 2 actors, same actor IDs and joint pivots; documented correspondence |
| **VM-01C View-specific articulation** | **PASS** | all view rigs validate; rear views correctly declare no expression channels |
| **VM-01D Cinematic orientation** | **PASS** | actual rear-view over-the-shoulder clip |
| **VM-01E Direction-aware motion** | **PASS with limitation** | reverse step 33 px, slide 0; true lateral step unsupported |
| **VM-01F Contact continuity** | **PASS with qualification** | max support-switch jump reduced; dual shadows are not light transport |
| **VM-01G Facial performance** | **PASS with qualification** | reusable channels and 3 clips; perceived emotion NOT_EVALUATED |
| **VM-01H Reuse** | **PASS** | two actors, two productions, generic action schema |
| **VM-01I Protected information** | **PASS** | 18/18 checks |
| **VM-01J Reliability** | **PASS** | selected clips and revised film rebuild byte-identically; retreat content-equivalent (SSIM 0.9984, source PNGs identical); 504 tests |
| **VM-01K Artistic assessment** | **NOT_EVALUATED** | blind package retained |

**Overall: PARTIAL / QUALIFIED PASS.** The reusable improvements are real, but
lateral stepping remains an approximation and no human has assessed the
revised film. **Artistic quality: NOT_QUALIFIED. Perceived emotion and human
preference: NOT_EVALUATED.**

## 3. Honest limits

- Alternate views are discrete 2D substitutions, not continuous 3D rotation.
- Rear views have no facial expression channels; this is expected occlusion,
  not identity loss.
- True lateral hip abduction is not representable with the current 14-joint
  sagittal rig. The Corridor restaging is cut-based.
- The dual contact shadow is an authored continuity aid, not physical light
  transport.
- The shoulder-gusset variants fill the gap but introduce a rounded bulge;
  both are rejected. Awakening F-01 remains **OPEN**. Do not add another local
  shoulder patch; revisit only with a different joint construction or
  representation.
- The Awakening retreat clip is content-equivalent on rebuild (SSIM 0.9984,
  identical PCM audio) but not byte-identical because of video encoding.
- No human observer has scored character recognition, naturalness or emotional
  communication.
- VP-02, VS-09, VS-10 and VH-10 were not started.

## 4. VI-01A preparation

VI-01A was authored in a separate worktree/branch (`vi-01a-evaluation`, commit
`15c5fdb`) against VP-01 at `749e1ac`. It contains 14 development cases and 12
held-out cases, separate held-out labels, scoring rules and an independence
record. No model comparison was executed.

VI-01A-GATE-1 is now **CLOSED_WITH_LIMITATION** on branch
`vi-01a-gate-closure` at `7f7ecd4` and tag `vi-01a-evaluation-v1.0.0`:

- independent held-out qualification is **not established**;
- no independent label custodian, execution owner, scoring owner or reviewer is
  assigned;
- held-out labels remain on the shared filesystem and are reachable by the
  implementation agent;
- prompts, model route, decoding settings, attempt policy and scoring-script
  hash are not registered.

The set may be used only as a **separate-author, non-blind operational
comparison** if the owner explicitly accepts that limitation. Do not describe
such a run as independent held-out qualification.

## 5. Recommendation

Use the rear-view and direction-aware capabilities in the next production, but
do not claim 3D actor orientation or natural gait. The next specialist work
should be a proper hip-abduction/lateral step channel and a human review of the
existing blind package. Do not start VP-02 automatically.
