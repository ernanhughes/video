# VP-01 — Resource profile

## 1. Measured phases

| Phase | Wall time | Evidence |
|---|---:|---|
| Source freeze and provenance | not separately timed | `source/source.json` |
| Actor/environment/audio build | not separately timed | `assets/assets.json`, `audio/dialogue.json` |
| Model director call | 90.27 s | `director/result.json` |
| Initial 82 s vector film | 1,590.11 s (26.5 min) | `film-initial.json` |
| First correction pass (s1, s4, s10, s11) | 296.13 s (4.9 min) | `candidates/corrected-pass1/film.json` |
| s11 exit correction | 90.85 s (1.5 min) | `film-corrected.json` |
| Diagnostic transfer call | 67.52 s | `diagnostics/transfer/result.json` |
| Full vector clean rebuild | 1,380.70 s (23.0 min) | `film-rebuild.json` |
| New VP-01 tests | 1.75 s | pytest |
| Full canonical suite | **483 passed** (468 at VS-08S; 15 new VP-01 tests) | pytest |

Total measured inference/render time: **3,515.6 s (58.6 min)** including the
initial film, both correction passes, the director call, the diagnostic
transfer call and the full clean rebuild. Asset construction and the full
regression suite are additional.

The initial film is slow because it renders two articulated SVG actors for
2,460 frames. The corrected pass reuses unaffected shots and rerenders only the
affected ones. This is the intended production economics: correction should not
require a full rerender when the defect is local.

## 2. Media

| Artifact | Size | Duration |
|---|---:|---:|
| `film-initial.mp4` | 3,649,778 bytes | 82.0 s |
| `candidates/corrected-pass1/film.mp4` | 3,646,072 bytes | 82.0 s |
| `film-corrected.mp4` | 3,640,941 bytes | 82.0 s |
| `film-rebuild.mp4` | 3,640,941 bytes | 82.0 s |
| `audio/corridor-mix.wav` | 7,232,444 bytes | 82.0 s |
| Production directory | ~62 MB | — |

Video: H.264, 1280×720, 30 fps, yuv420p. Audio: AAC in the films; 44.1 kHz mono
16-bit WAV sources.

## 3. Model use

- Director: one free Worker call, `opencode/mimo-v2.6-flash-free`, 90.27 s.
- Diagnostic transfer: one free Worker call, same model, 67.52 s.
- No paid inference.
- No Jeveration or other image-generation model.
- No model training.
- No new checkpoint download.
- No Ollama.

Token usage and monetary cost were not reported by the free route. They are
not invented here.

## 4. Hardware

- CPU rendering: rsvg-convert, Pillow, FFmpeg.
- GPU: not used for VP-01.
- Peak memory: not instrumented.
- No exclusive GPU lease was required because no GPU inference ran.

## 5. What dominates cost

The dominant cost is per-frame SVG actor rendering, not model direction or
audio. The next production can reduce this by:

- reusing more shots and correcting locally;
- caching repeated actor poses where the performance permits;
- rendering only the moving region of the stage;
- keeping the native stage but avoiding redundant full-frame composites.

No optimisation was implemented in VP-01; the measured cost is retained as the
baseline for the next production.


