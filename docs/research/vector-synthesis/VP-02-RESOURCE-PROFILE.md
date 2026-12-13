# VP-02 — Resource profile

## 1. Measured phases

| Phase | Wall time | Evidence |
|---|---:|---|
| Model director call | 114.94 s | `director/result.json` |
| Initial 74 s vector film | 780.85 s (13.0 min) | `film-initial.json` |
| s11/s12 corrected shot rerender + film | 104.13 s | `film-corrected.json` |
| Compiler panel rebuild | 19.11 s | `compiled/compiler.json` |
| Clean rebuild / recomposition | 98.13 s | `clean-rebuild.json` |
| Full canonical suite | 516 passed in 70.34 s | pytest |

Total measured specialist work: approximately **1,260 s (21.0 min)**, excluding
initial asset inspection and report authoring.

## 2. Media

| Artifact | Size |
|---|---:|
| `film-initial.mp4` | 2,132,040 bytes |
| `film-corrected.mp4` | 2,147,785 bytes |
| `compiled/film-panel.mp4` | 2,600,046 bytes |
| Production directory | see repository inventory |

## 3. Model and hardware

- One free Worker director call: `opencode/mimo-v2.6-flash-free`, 114.94 s.
- No paid inference, new checkpoint, Ollama or Jeveration.
- CPU rendering: rsvg-convert, Pillow, FFmpeg.
- GPU: not used.
- Peak memory: not instrumented.

## 4. Cost character

The initial vector render dominates. Correcting only s11/s12 cost 104 s, versus
781 s for the initial film. The repaired compiler path renders the 18-shot
panel animatic in ~19 s once compiled.

## 5. What is not measured

- Initial manual inspection and source-selection time.
- Report authoring time.
- Human review time.
- Peak memory and exact CPU utilisation.
- Token usage/cost for the free director route.
