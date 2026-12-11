# VS-01 — Persistent semantic vector component contract

Implementation: `VectorComponent`, `VectorComponentMap`,
`validate_component_map`, `VectorRevision`, `apply_vector_revision` in
`src/video_harness/vector.py`.

## 1. Contract

A component map is an **explicit annotation over real SVG group ids**:

```json
{
  "schema_version": "0.1",
  "asset_id": "CHAR-AVERY",
  "version": "v1",
  "source_sha256": "<sha256 of the exact SVG text>",
  "components": [
    {
      "id": "costume",
      "group_id": "costume",
      "parent": "character",
      "role": "coat",
      "bbox": [160, 255, 192, 240],
      "anchors": {"chest": [256, 300]},
      "pivot": null,
      "allowed_transforms": ["translate", "rotate", "scale"],
      "palette_roles": ["coat"],
      "visible": true
    }
  ]
}
```

Rules:

- component id and group id must be unique;
- every group id must exist in the validated SVG;
- parent must exist; parent cycles rejected;
- anchors must lie inside the declared bbox;
- bbox must be positive;
- source digest must match the exact SVG bytes;
- semantic labels come from the map, never from automatic path analysis;
- allowed transforms are a subset of `translate/rotate/scale`.

## 2. Bounded revisions

| Op | Parameters | Scope rule |
|---|---|---|
| `recolour` | `attribute` (fill/stroke/stop-color), `color` | only descendants of the selected component; `none/transparent` skipped |
| `transform` | `transform` (allowed functions only) | selected group only; rejected if the component disallows that function |
| `visibility` | `visible` bool | selected group `display` |
| `update_text` | `element_id`, `text` | element must be `<text>` inside the selected component |

An unknown component raises `VectorError`. Invalid colour, transform,
element or SVG fails closed. Every successful revision returns a
structural diff (element, attribute, before, after), original digest and
revised digest. The original SVG is never overwritten by the API.

## 3. Production demo

Location: `examples/harness/vector-synthesis/`.

Sources:

- `assets/character-avery.svg` — persistent vector character with groups:
  `head`, `hair`, `torso`, `costume`, `arm-left`, `arm-right`, `leg-left`,
  `leg-right`, `emblem`, `name-label`;
- `assets/prop-signal-lamp.svg` — reusable prop;
- `assets/environment-lab.svg` — reusable environment;
- explicit component maps for character and prop.

Revisions retained:

| Revision | Operation | Output | Diff |
|---|---|---|---|
| costume recolour | `recolour` costume fill `#2F4C6A` → `#8A4A5A` | `revisions/character-avery.costume.svg` | 1 element |
| emblem hidden | `visibility` false | `revisions/character-avery.revised.svg` | 1 element |
| arm pose | `transform` rotate −22° | `revisions/character-avery.pose.svg` | 1 element |

The recolour and visibility revisions are applied sequentially with the
component map digest updated between steps; the original is preserved.
Each revision carries before/after digests in `manifest.json`.

Demo outputs:

- previews: character, revised character, pose, environment, prop;
- `contact-sheet.png`;
- `project.json` — canonical `VideoProject`, two 3-second scenes with
  programmed character translation;
- `film.mp4` — 6.000 s, 1280×720, 30 fps, 80,089 bytes, rendered by the
  existing FFmpeg renderer;
- `manifest.json` — asset entries, digests, validation metrics, revisions,
  project digest, film digest, ffprobe result, render/build wall time.

Validation: `video validate examples/harness/vector-synthesis/project.json`
→ OK. The first build exposed a real integration defect: duplicate layer ids
across scenes caused renderer layer reuse; ids were made unique and the
production re-rendered.

## 4. Compatibility

- Asset identity uses the existing `AssetEntry` (`kind`, `path`, `sha256`,
  `tags`, `provenance`); no new catalogue.
- The canonical timeline remains `VideoProject`; SVG is rasterised for the
  qualified FFmpeg path.
- No runtime code imports `tools/svg01`; the demo tool imports runtime
  contracts only.

## 5. Limits

- No native SVG layer in FFmpeg; Remotion SVG loading is unqualified.
- No gradient/mask/use demonstration in the demo (profile supports them; the
  assets do not exercise them).
- Component maps are manual annotations; no semantic auto-discovery.
- No SVG-native animation; motion is VideoProject x-animation.
- Visual quality is illustrative, not a benchmark of aesthetic quality.

## 6. Verdict

Safe profile: **PASS**. Persistent components: **PASS for the demonstrated
character/prop**. Bounded revision: **PASS**. Native vector rendering:
**NOT_EVALUATED** (raster preview path used).
