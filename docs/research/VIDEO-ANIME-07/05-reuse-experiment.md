# 05 — Production Reuse Experiment (A/B)

New scene (narrative, both arms identical): “Aria walks through the café at
dusk, then picks up a book and places it across the desk.” Two shots
(walk 72f, interaction 96f), 1280×720, 24 fps.

- **A (manual)**: two manifests hand-specified from prior structures
  (`plan_manual.py`); no catalogue, no recipes, zero assets reused.
- **B (library)**: `plan_with_library.py` materialises both shots from the
  catalogue, recipes and knowledge; 11 reusable items referenced.

## Measured (`.tools/anime07/ab_report.json`)

| Metric | A manual | B library |
| ------ | -------- | --------- |
| Assets reused | 0 | **11** (aria, motion, 2 envs, costumes, props, 4 knowledge) |
| Authored literal values (prep script AST) | 137 | **66 (−52%)** |
| Preparation script runtime | 7 ms | 6 ms |
| Manifest leaf fields | 849 | 912 (embedded world state; not authored effort) |
| Structural validation | pass | pass |
| Render time (2 shots) | 56 s | 56 s |
| Evaluator failures (media checks) | 0 | 0 |
| Visual equivalence (PSNR A vs B) | walk **inf** (identical), book 39.3 dB | — |

Human-preparation proxy: A required re-specifying camera, lighting, world,
state and interaction fields; B required two asset ids and a narrative.
The literal count (−52%) and reuse count (11 vs 0) are the objective proxies;
self-reported authoring minutes are not claimed as independent evidence.

## Verdict

The accumulated infrastructure **did** reduce preparation effort while
producing the same validated scene (walk output pixel-identical). Caveats:
one scene family, one author (agent), and B's world blocks are embedded, so
manifest size is larger even though authored effort is lower.
