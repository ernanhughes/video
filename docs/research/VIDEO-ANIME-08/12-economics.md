# 12 — Production Economics

## Measured effort (this stage, agent-authored; human-time proxy)

| Phase | Time / count |
| ----- | ------------ |
| Screenplay + beat/capability check | ~15 min authoring |
| Storyboard/shot list + recipes | ~25 min |
| Library/asset discovery + 1 env version | ~15 min (automated materialize <1 s) |
| Shot manifest build (7) | <1 s scripted |
| Preview/quality (matte) renders | included in shots |
| Blender final renders | **233.7 s GPU** (7 shots + 1 revision re-render) |
| Focused revisions | 2 (f08 35 s, f06 27 s) |
| Audio synthesis + mix | ~20 s CPU |
| Film assembly (validate + FFmpeg + mux) | ~35 s |
| Test suite | ~12 s |
| **GPU total** | **≈ 4 min** |
| **Monetary** | **$0** |
| New assets created | 0 characters/motions; 1 environment version; 2 recipes |
| Assets reused | 9 catalogue assets + 4 knowledge items |
| Shots rendered / revised / reused unchanged | 7 / 2 / 5 |

## Bottlenecks (measured)

1. Blender render time scales with frames (≈0.4–0.55 s/frame at 720p) — the
   dominant cost, but minutes not hours.
2. Authoring manifests is now scripted; the remaining manual step is creative
   decisions (screenplay, framing intent).
3. Audio is local and cheap; the limitation is expressiveness, not cost.

Projection for a 5-minute film at this rate: ≈ 35–40 min GPU, $0, plus
directorial time — clearly feasible. This is an estimate, not measured.
