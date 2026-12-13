# VIDEO-PHASE-04 — Baseline

Established 2026-12-13 after VP-02R closure.

## 1. Repository baseline

| Item | Value |
|---|---|
| Repository | `C:\Projects\video` |
| Branch | `main` |
| Executable baseline | `1e66adf` (VP-02 merged at `619e253`, counts updated at `1e66adf`) |
| Phase 04 programme merge | `d08fcba` (documentation and contract tests only) |
| Production canonical suite | **516 passed**, 2 warnings, 70.34 s |
| Phase 04 document-contract tests | **8 tests** added on `phase-04-programme` |
| Combined suite after programme merge | **524 passed**, 2 warnings, 86.67 s |
| Python | 3.13.15 in `venv` |
| Test command | `$env:PYTHONPATH="src"; .\venv\Scripts\python.exe -m pytest -o addopts="" -q -p no:cacheprovider` |
| Working tree | clean except test-generated `runs/receipts.jsonl`, restored before commit |

The programme-plan documentation commit is expected to be documentation-only and
must not change the executable baseline. Workstreams branch from the latest
`main`; the production baseline remains `1e66adf` until a workstream changes
runtime behaviour through its own gate.

## 2. Verified host environment

| Component | Verified value |
|---|---|
| OS | Windows 11 Pro, version 10.0.26300 |
| CPU | Intel Core i9-12900KF, 16 cores / 24 logical processors |
| RAM | 134,074,232 KB visible (~128 GiB); 69,060,804 KB free at inspection |
| GPU | NVIDIA GeForce RTX 2060, 12,288 MiB VRAM, driver 610.88 |
| System disk | C: 2,338,546,339,840 bytes free (~2.18 TiB) |
| FFmpeg | 9.0.1-full_build (gyan.dev) |
| Blender | 4.5.16 LTS at `.tools/blender-4.5.16-windows-x64/blender.exe` |
| Worker | **stopped**; last background service timed out. Not required for Phase 04 planning. |

Do not assume these values remain fixed. Re-verify before a workstream makes a
resource claim.

## 3. Accepted production baselines

| Production | Selected artifact | SHA-256 |
|---|---|---|
| The Awakening / hybrid corrected | `productions/awakening-hybrid-v2/film-corrected.mp4` | `424654a470f5bc9a993f3299f685a3921dff55dcd1e97a2b2a5c3ecca3b0285b` |
| The Corridor (VP-01) | `productions/vp-01/film-corrected.mp4` | `7ce83c0ce7b174ec2dae8cdf95c0d07f8520f8d5cf9bfa37fa61a91a86b67b95` |
| The Corridor revised (VM-01) | `productions/vm-01/film-revised.mp4` | `94a5805d…0eeb96` (full digest in VM-01 results) |
| One Good Day (VP-02) | `productions/vp-02/film-corrected.mp4` | `4a7853003c07e629fed4702bc7a28fa93d97deec595532bbbcc64b5200088ae5` |

VP-02 initial candidate `8d13ca2d…f648ae39` and corrected shots are retained.
Permanent baseline artifacts must not be modified by Phase 04 workstreams.

## 4. Accepted capability baseline

- 516 passing tests.
- 0 artistically qualified capabilities.
- Fully supported, production-demonstrated: rigid SVG rigs, six discrete views,
  contact-constrained walk/backward step, `restage_cut`, facial channels,
  persistent vector environments, SAPI dialogue, world state, prop ownership,
  FFmpeg composition, protected-information checks and split reproducibility.
- Supported with explicit limits: hybrid Blender environments, shot-level reuse,
  stylised interaction inserts.
- Unsupported: continuous 3D orientation from 2D views, true lateral stepping,
  full-body hand IK/contact, lip-sync, deformable faces, cloth/hair simulation,
  physical collision, emotional speech control, independent visual diagnosis.
- Not built: Video Studio workbench, dependency-aware incremental rendering,
  deformable or mesh-assisted actor pathways.
- Rejected under current conditions: wholesale complete-frame Jeveration
  synthesis.
- Blocked: independent held-out qualification (VI-01B) without custody, access
  isolation, a separate execution/scoring owner and reviewer sign-off.

## 5. Known baseline limitations

- Artistic quality is **NOT_QUALIFIED** for every production.
- Human preference and perceived emotion are **NOT_EVALUATED**.
- The shoulder seam F-01 remains open; no further local cap/gusset patch is
  permitted.
- VP-02 selected shot rerenders are content-identical at SSIM 1.0, not
  byte-identical. Recomposition is byte-identical.
- No audience evidence exists that any correction improved the viewing
  experience.
- Worker, paid inference, new checkpoints, Ollama and Jeveration retries are
  outside the authorised baseline.

## 6. Baseline rule

Every Phase 04 workstream must:

1. branch from the current `main`;
2. preserve the baselines above;
3. run its focused tests and the canonical suite before acceptance;
4. retain failed candidates;
5. record limitations honestly;
6. make no artistic qualification claim without actual human evidence.
