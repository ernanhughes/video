# VS-00 — Existing capability inventory

## 1. Existing SVG pipeline (`tools/svg01`)

| Capability | State | Notes |
|---|---|---|
| Basic shapes | yes | `rect`, `circle`, `ellipse`, `path` used |
| Paths | yes | generated and validated; ≤25 paths, ≤157 commands in current set |
| Groups / ids | yes | semantic ids such as `torso`, `head`, `helmet`, `arm_near` |
| Transforms | partial | `rotate` used in fallen poses; no general transform editor |
| Gradients | no | not used by current assets |
| Masks / clip paths | no | not used |
| Symbols / `use` | no | not used |
| Palette replacement | manual | palette dicts in generator; no bounded revision API |
| Text | generated rarely; old validator forbids | new safe profile allows static `<text>` |
| Validation | old ad-hoc validator | new profile validates XML, references, complexity, security |
| Raster previews | yes | `rsvg-convert` (D:\tools\rsvg-convert.exe) |
| Component composition | partial | groups exist but no explicit component map |
| Animation | no SVG animation | animation is performed by VideoProject/FFmpeg today |
| Asset versioning | partial | paths + manifest; no component contract |
| Runtime rendering | **no** | FFmpeg path needs raster; Remotion can load static `<Img>` (not tested with SVG) |

The 33 existing SVGs all pass the new safe profile. Machine-readable metrics:
`docs/research/vector-synthesis/evidence/existing-svg-metrics.json`.

## 2. Existing Video contracts

| Contract | Reuse decision |
|---|---|
| `VideoProject` / `Layer` / `Animation` | canonical timeline; SVG rasterised to PNG for the FFmpeg path in the demo |
| `AssetEntry` / `Catalogue` | used for SVG asset identity + SHA-256 + tags; no new catalogue |
| `CharacterRef` / `MotionRef` / `PoseTrack` | inspected; not needed for the static SVG character demo |
| `ShotManifest` / `WorldBlock` | inspected; not replaced; no second world model |
| `Provider` / `GenerationRequest` / `ExecutionReceipt` | untouched; no model inference in VS-01 |
| `publish_outputs` | used by tests for revision publication; demo uses exact-byte writes |
| `revision` / `RevisionPatch` | not modified; vector revisions are a separate bounded asset operation until promoted |

## 3. SVG profile coverage

The new `video_harness.vector` profile covers:

- static shapes, groups, paths, gradients, clip paths, masks, local `use`,
  static text;
- explicit element/attribute whitelist, local-reference graph validation,
  duplicate-id detection, recursion detection, complexity limits;
- component maps over real group ids (no inferred semantics);
- bounded recolour/transform/visibility/text revisions with structural diff;
- isolated `rsvg-convert` preview with timeout and validation-before-render.

It deliberately excludes animation (`animate*`, CSS), scripts, event
handlers, external references, embedded rasters, `foreignObject`, filters,
fonts and DTD/entities.

## 4. Model capability overlap

| Candidate | Local state | Integration decision |
|---|---|---|
| Qwen-SVG | research release, no weights/inference | not a capability; representation study only |
| Unlimited-SVG | weights available, no download approval | blocked qualification candidate |
| Existing language models | registry has Jeveration image + Qwen-VL observer; no general coding/LLM | text-to-SVG not executed |
| Classical vectoriser | no potrace/autotrace/magick installed | not executed |
| Remotion | installed node project; `<Img>` could load SVG | not qualified for SVG; raster path used |
| Blender | existing 3D path | unaffected |

## 5. Integration recommendation

Promote only what is demonstrated:

1. Safe SVG asset profile and component map (VS-01).
2. Raster preview/render adapter for the existing FFmpeg path.
3. Bounded vector revisions with structural diff and digest lineage.
4. Unlimited-SVG qualification only after explicit download authorisation.
5. Native SVG rendering (Remotion/FFmpeg filter) only when a production
   requirement justifies it.

## 6. Verdict

Existing capability overlap assessed: **PASS**.
New implementation kept below the canonical `VideoProject`; no competing
asset catalogue, timeline, provider framework or model registry.
