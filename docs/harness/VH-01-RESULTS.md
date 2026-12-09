# VH-01 — Results (recorded 2026-12-09)

## Code added

- `src/video_harness/__init__.py` — package surface (vocabulary only).
- `src/video_harness/capabilities.py` — 24-string `KnownCapability`
  vocabulary + descriptions.
- `src/video_harness/registry.py` — `ModelEntry` / `ModelRegistry`
  (schema 0.1), availability vs qualification ladders, consistency
  validators, `load_registry` / `save_registry` (sorted, stable),
  `upsert` (refresh without qualification downgrade).
- `src/video_harness/discovery.py` — read-only inspection of explicit
  roots (Jeveration install, HF hub cache, `.tools`, `tools/anime05`
  references). No subprocess, no imports of torch/model code, no
  persistence side effects.
- `src/video_cli/models.py` — `video models list|discover|inspect|check`,
  `video capabilities list`; `--json` on all; discovery read-only by
  default, `--apply` persists; check exit 0/2/1 (ready / not-ready / error).
- `src/video_cli/main.py` — registers the two groups (2 lines).
- `pyproject.toml` — adds `src/video_harness` to wheel packages.
- `tests/test_model_registry.py` — 21 tests, all passing.
- `config/models.json` — created by `video models discover --apply`
  (registry schema 0.1; contains one entry, `jeveration-local`).
- `venv` delta (environment only, not the repo): installed `hatchling`
  + `editables` to allow `pip install -e .` rebuilds.

No tracked production file was modified except `main.py` (2-line wiring)
and `pyproject.toml` (1-line packaging). No runtime module imports
experimental tools. No provider SDK added.

## Model installations discovered

- `jeveration-local` (family `jeveration`): installed at
  `C:/tools/Jeveration`, 8 capabilities
  (`image.text_to_image/edge_to_image/depth_to_image/colorize/style_transfer`,
  `vision.segmentation/depth/surface_normals`), native `[[512, 512]]`,
  qualification `unqualified`, adapter `none`. Registered with filesystem
  evidence (scripts present, venv interpreter present, LICENSE present).
- Hub cache: 16 cached repos incl. `linlinlinlinsdada/Jeveration`
  (`48c66dce…`), SD1.5, Wan2.1-T2V-1.3B (+VACE), Qwen2.5-VL-3B,
  Qwen3.5-4B, Qwen3-TTS, CLIP ViT-L/14, TA-TiTok tokenizer.
- Research-local: `.tools/anime05/models/{sd15,animatediff-motion-adapter-v1-5,
  Qwen2.5-VL-3B-Instruct,Wan2.1-T2V-1.3B-Diffusers,Wan2.1-VACE-1.3B-diffusers}`,
  `.tools/blender-4.5.16-windows-x64`.
- `C:/tools/theta` noted, not inspected (out of scope).

## CLI evidence (actual runs)

- `video models discover` → finds `jeveration-local`, lists hub cache and
  research-local notes, ends `Read-only: no registry changes written`;
  `config/models.json` confirmed absent afterwards.
- `video models discover --apply` → `Registry updated: …/config/models.json`.
- `video models list` → 1 entry, `availability=installed`,
  `qualification=unqualified`, `adapter=none`.
- `video models check jeveration-local` → `READY` (exit 0).
- `video models inspect jeveration-local` → full entry; resources shown as
  `measured=False`, no estimates.
- `video models inspect/check <ghost>` → `unknown model …` (exit 1).
- `video capabilities list [--json]` → 24 capabilities.

## Test results

- New: `tests/test_model_registry.py` — **21 passed**.
- Regression: full suite re-run after the change — **140 passed**
  (119 baseline + 21 new), zero failures.

## Existing functionality preserved

Showcase validate + ffmpeg render + ffprobe re-verified after the change
(unchanged outputs); `video --help`, `create/show/validate/revise/render`
untouched. `config/models.json` is the only new tracked data file; it
holds machine-local paths by design (per-machine registry).

## Known limitations / follow-ups for VH-02

1. ~~Checkpoint presence in `check` searches the installation + hub cache by
   filename (`rglob`) — adequate for VH-01, but a manifest of expected
   blob hashes would be stronger.~~ **Resolved in VH-02** via `models verify` with cached digests (`verified_at`, `qualified_identity`).
2. ~~`resources` for `jeveration-local` are unmeasured (`measured: false`);
   genuine VRAM/time measurement is VH-02 work (spec forbids estimating).~~ **Resolved in VH-02** — see `VH-02-RESOURCE-PROFILE.md`, `resources.measured=true`, `vram_gb=11.9` (WDDM upper-bound caveat).
3. ~~`discover --apply` merge rule keeps existing qualification — intended,
   but there is no `video models qualify` command yet; qualification changes
   are manual JSON edits. Proposed for VH-02 or VH-12.~~ **Resolved in VH-02** via `models qualify` (identity-bound, stale flag).
4. Jeveration dense tasks target indoor scenes (NYUv2-style); recorded in
   the entry notes, not enforced anywhere — adapter design must respect it. **Still open** (notes only, no gate).
