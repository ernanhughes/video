# VM-01 — Resource profile

## 1. Measured phases

| Phase | Wall time | Evidence |
|---|---:|---|
| Multi-view artwork build | 0.65 s | view sheet / manifest |
| Awakening retreat render | 58.29 s | `retreat.json` |
| Corridor over-the-shoulder clip | 209.09 s | `corridor-clips.json` |
| Corridor restaged s8 clip | 193.78 s | `corridor-clips.json` |
| Facial analytical clip | 111.93 s | `corridor-clips.json` |
| Facial unease clip | 105.44 s | `corridor-clips.json` |
| Facial disagreement clip | 109.02 s | `corridor-clips.json` |
| Dual-shadow clip | 157.20 s | `contact-shadow.json` |
| Selected-clip clean rebuild | 289.53 s | `clean-rebuild.json` |
| Panel animatic rebuild | 15.51 s | compiler repair evidence |
| Full canonical suite | 504 passed in 58.02 s | pytest |

Total measured specialist work: approximately **1,307 s (21.8 min)**, excluding
initial asset inspection, the joint-seam stills, report generation and the
first panel render.

## 2. Media

| Artifact | Size |
|---|---:|
| `film-revised.mp4` | 3,633,699 bytes |
| `clips/corridor-ots.mp4` | ~136 KB |
| `clips/corridor-restaged-s8.mp4` | ~247 KB |
| `clips/awakening-retreat-revised.mp4` | ~569 KB |
| `clips/corridor-facial-*.mp4` | ~200 KB each |
| `clips/corridor-shadow-*.mp4` | ~0.5–1 MB each |
| `productions/vp-01/compiled/film-panel.mp4` | 2,476,857 bytes |

## 3. Model and hardware

- No model inference in VM-01.
- No paid inference, no new checkpoint, no Ollama, no Jeveration retry.
- CPU rendering: rsvg-convert, Pillow, FFmpeg.
- GPU: not used.
- Peak memory: not instrumented.

## 4. Cost character

The dominant cost is per-frame SVG actor rendering and FFmpeg encoding. The
clean rebuild is faster than the initial clip set because it reuses the
established scripts and assets. The compiler repair is cheap once the project
is compiled: 15.51 s for the 17-scene panel animatic.

## 5. What is not measured

- Initial manual inspection time.
- Report authoring time.
- Human review time.
- Peak memory.
- Exact CPU utilisation.
