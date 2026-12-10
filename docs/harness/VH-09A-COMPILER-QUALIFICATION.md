# VH-09A — Compiler qualification

Source commit at qualification: `dab282440c29b261fe41eea396e72f799beb217f`
(revised compiler freeze). Prior VH-09 freeze: `26df7ea`. Compiler version
`vh09a-0.2`. Canonical environment: `venv/`, Python 3.13.15.

## 1. What the frozen compiler actually produces

Artifact audit (machine-readable in `vh09a-evidence/audit-*.json`):

| Production | Shots | Image layers | Character layers | Prop layers | x animations | Classification |
|---|---|---|---|---|---|---|
| Unseen Ledger v1 (`compiled/`) | 7 | 7 | 0 | 0 | 0 | animated storyboard |
| Unseen Ledger v2 (`compiled-v2/`) | 7 | 28 | 14 | 7 | 5 | programmed 2D staging |
| Held-out Ferry (`compiled/`) | 8 | 32 | 16 | 8 | 4 | programmed 2D staging |

V1 has one background panel per shot, panel zoom, captions and voice only.
V2 and the held-out production add separately rendered character sprites
and a prop sprite, with `x` animations on Video IR image layers. No layer
contains an articulated skeleton, facial rig or physics simulation.

Classification:

- **Static storyboard:** no.
- **Animated storyboard:** v1 — yes (panels + zoom + timed captions/voice).
- **Programmed character animation:** v2/held-out — partial: 2D translation,
  small reach offsets, prop attachment/hand-over.
- **Complete physical scene execution:** no (no 3D geometry, IK, contact or
  object physics).
- **Generative audiovisual synthesis:** no (no generative inference used).

## 2. Capability inventory at freeze

Inspected and reused:

- `video_runtime.cinematic.WorldState` — canonical ownership/position state,
  `pickup`, `release`, `check_teleport` (reused, not duplicated).
- `video_runtime.models.VideoProject/Animation` — existing IR and layer
  animation for visible staging.
- FFmpeg renderer, SAPI speech, deterministic template panels and
  procedural sprite assets.

Inspected, not integrated in this pass:

- `cinematic.ShotManifest/WorldBlock/PoseTrack/AriaAnim` — existing canonical
  contracts; no 3D world block was constructed for these scenes.
- `tools/anime02` Blender puppet — one rigged character walk exists and was
  verified in VH-07/VH-08; it is not wired into the VH-09A compiler.
- Writer BeatToShotCompiler and extraction services — no runtime imports;
  only the VE-00 audit documents exist in this repository.

Explicit gaps: second rigged character, articulated reach/contact, facial
performance, object physics, wind, umbrella asset, camera rig.

## 3. Generalisation integrity

| Item | Value |
|---|---|
| First unseen narrative authored after | `26df7ea` (VH-09 freeze) |
| VH-09A held-out narrative authored after | `dab2824` (VH-09A freeze) |
| Compiler source changes after `dab2824` | none (`no-post-freeze-compiler-changes.txt` is empty) |
| Source of narratives | authored in-session by the implementing agent |
| Independent external withholding | **No** |

Verdict: **process-held-out**, not an independently withheld evaluation.
The compiler was frozen before each narrative was written, and no compiler
code changed afterwards, but the same agent had full access to the compiler
and capability inventory. This is useful generalisation evidence; it is not
blind evaluation.

## 4. Reproduction commands

```powershell
# v1 storyboard (original held-out narrative, v0.1 contract)
python -m video_cli.main compile film `
  --narrative productions/unseen-ledger-v1/narrative.json `
  --out productions/unseen-ledger-v1/compiled --speech sapi

# v2 staged interpretation (typed actions/props)
python -m video_cli.main compile film `
  --narrative productions/unseen-ledger-v1/narrative-v0.2.json `
  --out productions/unseen-ledger-v1/compiled-v2 --speech sapi `
  --render build/vh09a/unseen-ledger-v2.mp4

# fresh held-out narrative
python -m video_cli.main compile film `
  --narrative productions/heldout-vh09a/narrative.json `
  --out productions/heldout-vh09a/compiled --speech sapi `
  --render build/vh09a/heldout-ferry.mp4
```

Recompiling each narrative twice produced byte-identical project, manifest
and all assets (18 assets v2; 19 held-out), with real SAPI speech.

## 5. Qualification verdict

Reusable storyboard compilation: **PASS**. Physical action compilation:
**PARTIAL** (2D staging only). The compiler's capabilities and limitations
are now explicitly recorded rather than inferred from a valid MP4.
