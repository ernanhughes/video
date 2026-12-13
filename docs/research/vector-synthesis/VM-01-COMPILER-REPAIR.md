# VM-01 — Compiler repair

## 1. Defect

The generic VP-01 panel animatic failed because the FFmpeg `-filter_complex`
argument exceeded the Windows command-line length. The source narrative was
valid; the renderer built one large filtergraph for all 17 scenes.

## 2. What did not work

The first attempted repair used `-filter_complex_script`. The installed FFmpeg
9.0.1 build does not expose that option (`Unrecognized option
'filter_complex_script'`). The option was removed from the implementation and
the failed attempt is recorded here rather than presented as a solution.

## 3. Implemented repair

`src/video_runtime/ffmpeg_renderer.py` now detects an over-limit command and
renders cut-only projects scene by scene:

1. Each scene becomes a one-scene `VideoProject`.
2. The scene command is checked against the same platform limit.
3. The scene is rendered to an intermediate MP4.
4. Scenes without audio receive a deterministic 44.1 kHz mono silence track so
   concat does not lose the audio stream.
5. The intermediates are concatenated with the FFmpeg concat demuxer using
   stream copy.
6. A `*.batches.json` manifest records scene command lengths and the concat
   command.

Non-cut transitions are refused rather than silently flattened. The repair is
scoped to the renderer; it does not change the VideoProject contract or the
narrative compiler.

## 4. Result

The previously blocked VP-01 panel project rendered:

- `productions/vp-01/compiled/film-panel.mp4`
- 17 scenes, 81.97 s, 1280×720, H.264 + AAC
- SHA-256 `bd379810…efbe4`
- batch manifest `film-panel.batches.json`

A second render to `film-panel-rebuild.mp4` reproduced the same SHA-256 in
15.51 s. This is a byte-identical rebuild of the repaired path.

## 5. Tests

- `tests/test_ffmpeg_filter_script.py` checks cut-only batching, manifest
  generation and concat assembly with a deterministic fake runner.
- The actual panel render is retained as integration evidence.
- Full canonical suite: **502 passed**.

## 6. Limits

- Batching is qualified for cut-only projects. Fade transitions still require
  the single-command path and may hit the same limit.
- The repair does not increase the Windows command-line limit or truncate the
  source narrative.
- Intermediate scene files are retained only in the batch directory; the
  final film and manifest are the production evidence.
