# VS-00/01/02 — Results and acceptance verdicts

Recorded 2026-12-11. Baseline main commit: `92682235d981fccc98b9031da26bd716fad155a6`
(VH-09A evidence). Branch: `vs-00-02-vector-synthesis`. VH-09A compiler and
VH-10 were not modified or started.

Canonical environment: `venv/`, Python 3.13.15. Full regression:
**380 passed, 0 failed, 0 skipped** in 91.6 s.

## 1. Separate verdicts

| Area | Verdict | Basis |
|---|---|---|
| VS-00 research audit | **PASS** | sources fetched, revisions/licences/release states separated |
| Qwen-SVG as capability | **NOT INSTALLABLE** | no weights, inference, params, licence or benchmarks |
| Unlimited-SVG local qualification | **BLOCKED_PENDING_AUTHORIZATION** | weights not downloaded; Linux/BF16/WSL2 unverified |
| Existing SVG capability inventory | **PASS** | 33/33 SVGs validate; runtime/renderer limits recorded |
| VS-01 safe SVG profile | **PASS** | 27 tests: scripts, externals, DTD, traversal, recursion, limits |
| VS-01 persistent components | **PASS (demo)** | explicit map over real groups; anchors/bbox validated |
| VS-01 bounded revision | **PASS (demo)** | recolour, hide, rotate; scoped diff and digests |
| VS-02 raster→vector benchmark | **NOT_EXECUTED** | model blocked; classical vectoriser unavailable |
| VS-02 semantic recovery | **NOT_EVALUATED** | no model output; no inferred labels |
| Production demo | **PASS (technical)** | 6.000 s MP4, 1280×720@30, 80,089 bytes |
| Native SVG rendering in Video | **NOT_EVALUATED** | FFmpeg path uses validated raster previews |
| Existing regression suite | **PASS** | 380 green, zero skips |

## 2. VS-00 research result

Verified 2026-12-11:

- **Qwen-SVG**: representation + tech report + demos only. No downloadable
  weights, no inference code, no disclosed parameter count, no benchmark
  table, no repository licence. It is not a model capability.
- **Unlimited-SVG**: real MIT model and inference code (HF 3B BF16, ~0.5B
  activated, 2048², Linux). Download requires explicit approval; local
  execution blocked.
- **code2video**: source preview only, Apache-2.0, not in the installer.
- Existing `tools/svg01`: 33/33 SVGs pass the new profile; basic shapes,
  paths, groups, rotate transforms, raster previews; no gradients/masks/
  symbols/native animation in current assets.

## 3. VS-01 production demo

Location: `examples/harness/vector-synthesis/`.

- Persistent character `CHAR-AVERY` with 10 semantic groups; explicit
  component map (digest-bound); reusable environment and signal-lamp prop.
- Bounded revisions retained: costume recolour, emblem hidden, arm rotate.
- Contact sheet + previews retained.
- Canonical `VideoProject`: two 3-second scenes, programmed character
  translation; `video validate` → OK.
- Film: **6.000 s, 1280×720, 30 fps, 80,089 bytes**
  (`film.mp4`). Existing FFmpeg renderer consumed rasterized SVG previews.
- The first demo build exposed a real integration bug: duplicate layer ids
  across scenes caused renderer layer reuse; ids were made unique and the
  film re-rendered. Test `test_vector_demo.py` now checks project validity,
  manifest digests and the film probe.

Resource measurements (this machine): demo build wall **2.18 s**, film
render wall **1.42 s**, SVG render subprocesses < 1 s each. Full metrics are
in `examples/harness/vector-synthesis/manifest.json`.

## 4. Safety / reliability

- SVG treated as untrusted: element/attribute whitelists, local-reference
  graph, recursion, duplicate ids, DTD/entities, external schemes, path
  traversal and complexity limits.
- Revisions are scoped to one component; invalid colours/transforms fail
  closed; original source retained; structural diff and both digests kept.
- Rendering is isolated with argv-only subprocess, timeout, validation
  before render and output existence checks.
- Revision publication is checked against existing `publish_outputs`/
  `.publish.complete` semantics in tests.
- No new asset catalogue, timeline, provider framework or model registry.

## 5. Limitations / non-claims

- FFmpeg has no SVG layer: SVG is rasterised for the qualified render path.
  Remotion SVG loading is unqualified.
- The demo exercises static shapes/paths/groups/text, not gradients, masks,
  clip paths or `use`; those are allowed by the profile but not demonstrated
  in production.
- No SVG-native animation; motion is VideoProject x-animation.
- No component auto-discovery: mappings are explicit and manual.
- No Unlimited-SVG execution, fidelity, memory, speed or editability claim.
- No Qwen-SVG model or CodeAudio decoder was executed.
- Visual quality is illustrative; no artistic benchmark is claimed.

## 6. Next decision

1. Accept VS-01 and the safe profile; then either authorise Unlimited-SVG
   download for VS-02A/B in an isolated WSL2/Linux environment, or proceed
   to VS-03 with an authorised text model. Do not auto-commence either.
2. Do not register Qwen-SVG as installed/executable.
3. Do not replace `VideoProject` with SVG.
