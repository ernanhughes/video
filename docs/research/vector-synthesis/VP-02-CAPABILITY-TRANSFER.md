# VP-02 — Capability transfer

## 1. Classification

| Class | Count | Examples |
|---|---:|---|
| A. Direct reuse | 10 | 14-joint rig, view sidecars, walk/step_back, facial channels, SVG renderer, compositor, compiler, SAPI, findings, VideoProject |
| B. New configuration | 4 | new actors/views, kitchen set, 13-line narrative, 12-shot timeline |
| C. New artwork | 3 | Patrick, Sheila, kitchen/props |
| D. General capability extension | 0 | none added by VP-02 |
| E. Scene-specific implementation | 2 | kitchen foreground occlusion; pen/envelope insert |
| F. Unsupported | 5 | true lateral step, lip-sync, deformable face, physical collision, 3D orientation |

VP-02 benefited from the VM-01 compiler/caption repairs and the `restage_cut`
separation, but did not add a new general animation or asset subsystem.

## 2. What transferred

- The accepted 14-joint rig and view-specific rigs.
- Contact-constrained forward walk and direction-aware backward step.
- Facial channels and recipes.
- Multi-view rear compositions.
- The repaired scene-batched compiler path.
- The textfile caption fix for apostrophes.
- WorldState ownership transitions.
- VideoProject/FFmpeg publication.

## 3. What did not transfer

- Full-body hand IK for the pen handoff.
- A profile actor view.
- True lateral stepping.
- Lip-sync or deformable faces.
- Dog actors (the dogs are set dressing only).
- A reusable environment kit; the kitchen is new scene artwork with reusable
  construction patterns.

## 4. Measurement

- Source requirements: 21; 15 supported, 2 requires adaptation, 4 unsupported.
- Actual new general capabilities: **0**.
- Scene-specific implementations: **2**.
- Director: 12/12 proposed actions resolved; raw JSON valid.
- Compiler: 18 shots, 81.647 s, actual dialogue audio, panel film rendered.
- Selected production: 74.0 s, 12 shots.

## 5. Interpretation

The production is another configuration-and-artwork film on the existing
architecture. That is the intended transfer result. It does not establish that
arbitrary books can be produced without new artwork, nor that the acting is
convincing.
