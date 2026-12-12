# VS-06 — Resource profile

Measured on the canonical Windows host, 2026-12-12. GPU inference was not used
for frame generation. Unknown values are marked unknown, not estimated.

## 1. Production media

| Measure | Value |
|---|---|
| Final film | 1,524,895 bytes, 30.000 s, 1280×720, 30 fps, H.264/AAC |
| Shots | 7 MP4s (3/4/4/8/3/4/4 s) |
| Dialogue assets | four retained WAVs (99,012 / 118,860 / 63,298 / 78,142 bytes) |
| Scene mixes | seven 44.1 kHz mono WAVs |
| Contact sheet | 14 stills |
| Comparisons | original-vs-vector 30 s; vector-actors 12 s |
| Trace | 900 frames + 246 speech rows |
| Peak GPU memory | none (no GPU inference) |
| Peak host memory | unknown (not instrumented) |

## 2. Build timings

### Clean-clone rebuild at `82e25e6`

| Step | Wall time |
|---|---|
| Asset preparation (environment, terminal states, Theo rig, copies) | **1.98 s** |
| Film build (900 frames, 2 actors, encode, audio, project) | **160.57 s** |
| Canonical contracts (world, shots, pose track, catalogue) | **0.28 s** |
| Reports (contact sheet, comparisons, HTML) | **3.66 s** |
| Model-proposal stills (no model rerun) | **1.49 s** |
| **Clean rebuild total** | **≈167.98 s** |

### Working-tree measurements

| Step | Wall time |
|---|---|
| Film rerender after bounded corrections | 141.33 s |
| Director experiment (free model call, Worker) | 84.13 s |
| Full regression suite | 84.98 s |
| Full suite count | 437 passed |

Asset preparation and report generation were not separately instrumented in
the working tree; the clean-clone values above are the measured figures.

## 3. Model execution

| Item | Value |
|---|---|
| Production model calls | 1 |
| Model | `opencode/seaglass-alpha-free` |
| Backend | Worker → OpenCode ACPX |
| Director elapsed | 84.13 s |
| Request id | `wrq_db24074bafd706ce4b4bf4c79e1bba37` |
| Prompt/output retained | yes, under `director/` |
| Billed cost | not reported by Worker; free route |
| Token counts | unknown (Worker result does not expose them) |

Auxiliary execution:

- one free `opencode/seaglass-alpha-free` smoke call was used to verify the
  route;
- one OpenCode CLI help invocation during capability discovery was routed by
  Worker to `opencode/gpt-6.3-astra` and returned help text. It was not used in
  the film, and no billed cost was reported. This is retained here for honest
  accounting rather than omitted.

## 4. One-time vs repeated

One-time/rarely repeated:

- environment plate, terminal state revisions, Theo derivation, character
  manifests, contracts, director proposal;
- dialogue retention and SAPI assets (reused from the frozen production).

Repeated per film render:

- pose evaluation and SVG rasterisation (900 frames × up to 2 actors);
- PIL compositing/crops;
- FFmpeg shot encodes and final project render;
- audio mixing and comparison encoding.

## 5. Economics

- No paid inference, no new checkpoint downloads, no Ollama.
- The director route is free; its actual monetary value is unknown/zero in the
  reported result.
- Production is CPU/FFmpeg-bound; the dominant cost is SVG rasterisation and
  compositing, not model inference.

## 6. Reproducibility note

The retained model proposal is deterministic input to the report stills. Clean
rebuild does **not** rerun the nondeterministic model. The film and all media
hashes reproduce; see `VS-06-CLEAN-REBUILD.md` and `clean-rebuild.json`.
