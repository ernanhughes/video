# VS-02R — Results and acceptance verdicts

Executed 2026-12-11. Pinned checkpoint `b6398465…`, reviewed local code,
BF16, RTX 2060 via WSL2, exclusive GPU lease. Four conversions (budget:
five). No paid service, no system driver change, no canonical `venv/` change.

## 1. Separate verdicts

| Area | Verdict | Basis |
|---|---|---|
| Installation | **PASS** | isolated WSL2 venv; torch 2.6 CUDA 12.4 |
| Local execution | **PASS** | 4/4 model runs completed; no OOM |
| Numeric compatibility | **PASS (BF16)** | BF16 matmul + full model run; FP16 not needed |
| Resource suitability | **PASS WITH CAUTION** | peak ~11.8 GB of 12 GB; no headroom |
| Technical SVG validity | **2/3 unique outputs accepted** | CHAR-001 rejected by safe profile |
| Visual fidelity | **MIXED** | simple icon moderate; editorial weak; CHAR-001 not rendered |
| Structural editability | **PASS for simple icon** | 3/3 revisions, 0 out-of-scope changes |
| Semantic recovery | **PARTIAL** | named groups in simple icon; weak/blocked elsewhere |
| Animation readiness | **NOT_EVALUATED** | static vector assets, no rig |
| Reproducibility | **PASS** | repeat raw SVG byte-identical |
| Governance | **PASS** | lease, receipts, safe gate, raw retention, cleanup |
| Production qualification | **NOT GRANTED** | one good icon is not model qualification |

## 2. Execution evidence

| Run | Status | Load s | Infer s | Peak GPU MiB | Raw bytes | Safe profile |
|---|---|---|---|---|---|---|
| simple soldier | success | 15.04 | 44.59 | 11,851 | 3,525 | PASS |
| editorial soldier | success | 14.04 | 13.27 | 11,868 | 964 | PASS |
| CHAR-001 | model success, **asset rejected** | 7.57 | 229.64 | 11,837 | 18,118 | FAIL |
| simple repeat | success | 31.77 | 55.19 | 11,700 | 3,525 | PASS |

- Repeat raw SVG SHA-256:
  `a55a14ca7fcb5b435844f7dd5ffa041f2dfcd0c1129ff2cdd8359f8c7b0a64c7`.
- Weight SHA-256:
  `50b172bc0f6537cb5c941f3fd0e449e0a96758f2dafde79d42799c648f818cdc`.
- Cleanup after each run returned near baseline (2.6–2.9 GB); lease released.
- Peak ~11.8 GB leaves little margin; do not run with Jeveration or other
  GPU users.

## 3. Technical / visual / structural

- Simple soldier: 38 elements, 27 paths, 136 commands, 9 semantic groups;
  MAE 3.43/255, foreground IoU 0.9149. Component map valid; torso recolour,
  backpack removal and leg rotation all succeeded with 0 out-of-scope
  changes.
- Editorial soldier: 13 elements, 7 paths, 5 groups; MAE 4.13/255, IoU
  0.8222; visually weaker (arms/side detail lost).
- CHAR-001: well-formed XML but unsafe profile (`<pattern>`,
  `patternUnits`, duplicate ids, recursive reference); **not rendered**,
  not promoted. This is the Jeveration→vector path failure.
- No independent human artistic review was performed; automated metrics are
  not a substitute.

## 4. What this establishes

Unlimited-SVG can run locally on this machine in BF16 and can produce
compact, sometimes semantically named vector assets. The simple soldier is
a useful editable asset; the model is not uniformly reliable, and unsafe
output is real. The VS-01 safe gate is mandatory.

## 5. What it does not establish

- Production qualification, general visual fidelity, or semantic recovery
  across images.
- Animation readiness; groups are static and not rigged.
- 2048×2048 viability on this GPU; only 1024×1024 was exercised.
- FP16 fallback behaviour; not needed and not tested.
- Any claim that Jeveration→vector is a usable pipeline.

## 6. Artifacts

`docs/research/vector-synthesis/evidence/vs02r/`:

- source images, raw SVGs, previews, inspect receipts;
- simple-soldier component map, locality and fidelity JSON;
- revised previews (torso recolour, backpack removed, legs rotated);
- CHAR-001 raw failure and inspection report;
- repeat run and model hashes;
- contact sheet.

Installation/security/resource/benchmark/semantic docs accompany this file.

## 7. Recommendation

Keep Unlimited-SVG as an **experimental, non-production** conversion tool.
If pursued, next work is: safe sanitisation research, more corpus items,
independent visual review, and a memory-reduction path (quantization or
offload) before larger images. Do not make it a Video dependency. Do not
commence VS-05/VS-06 automatically.
