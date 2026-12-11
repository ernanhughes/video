# VS-03 — Production review

## 1. Artifact

`examples/harness/vector-operations/`:

- `assets/` — operation-compiled character, door, terminal, lamp SVGs,
  component maps, raster previews, shared environment;
- `revisions/` — arm-raised character, open door, terminal-received label,
  lamp-off state;
- `contact-sheet.png`;
- `project.json` — canonical `VideoProject`, two 3-second scenes;
- `film.mp4` — 6.000 s, 1280×720, 30 fps, 48,444 bytes;
- `manifest.json` — operation counts, digests, revisions, project/film
  digests, ffprobe result, build/render timings.

`video validate examples/harness/vector-operations/project.json` → OK.

## 2. What is demonstrated

- The same character asset is reused in both shots (second shot uses the
  arm-rotated revision of the same component map).
- Independent component rotation is visible via a separate arm pose asset.
- Object-state transitions are visible: closed → open door, lamp on → off,
  terminal label locked → received.
- Programmed character translation is present in both shots.
- Actual MP4 through the existing FFmpeg `VideoProject` renderer.
- Operation-built assets pass the accepted safe SVG profile; component maps
  validate; no layer-id collision.

## 3. What is not demonstrated

- **No language model produced the operation sequences.** They are
  deterministic fixtures authored for the demo. Model-driven construction is
  NOT_EVALUATED.
- No articulated skeletal motion: arm rotation is a pose variant, not a
  performance rig.
- No audiovisual audio track; this is a silent technical demonstration.
- No native SVG rendering in Video: assets are rasterised before FFmpeg.
- Door/lamp/terminal states are asset variants, not a canonical world-state
  transition system. WorldState integration remains future work.
- No claim of cinematic quality.

## 4. Resource measurements

| Measure | Value |
|---|---|
| Build wall | 1.44 s |
| Render wall | 1.05 s |
| Film size | 48,444 bytes |
| Character operations | 19 |
| Door operations | 9 |
| Terminal operations | 7 |
| Lamp operations | 7 |

## 5. Verdict

Production integration of operation-built vector assets: **PASS
(technical)**. Model-driven production: **NOT_EVALUATED**. Animation
readiness: **PARTIAL** (component pose variants and translation, no rig).
