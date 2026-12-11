# VS-03R — Model runs and generation evidence

## 1. Route selection

| Route | Status | Decision |
|---|---|---|
| `opencode/muse-ember-1.1-free` | active, input/output cost **$0** | **used** |
| `opencode-go/muse-ember-1.1-free` | active, $0 | equivalent free route |
| `opencode-go/muse-spark-1.3-contributor` | active, **$0.10 input / $0.20 output per M tokens** | **not used** — not free in provider metadata; avoids unapproved paid inference |
| `opencode-go/beam-contributor` | active, $0 | available second model, not exercised in this bounded run |
| Ollama | installed on host | not used, per directive |

Exact model identity: `opencode/muse-ember-1.1-free`.

## 2. Sessions / prompts

Three independent generation sessions were used, one per approach:

| Approach | Session | Prompt shape |
|---|---|---|
| direct | `ses_d991fff7effe6jNQx8fQBV4cWu` | generate three standalone SVGs, no profile checklist |
| constrained | `ses_d991fff7bffeK05rDb8nuOImxi` | same objectives + explicit VS-01 element/attribute constraints |
| operations | `ses_d991fff72ffeKZ3XYY5upB2FuY` | three JSON arrays of typed graphical operations |

All used identical objectives: soldier (side view), science-fiction engineer
(front view, navy uniform, silver emblem), laboratory terminal (teal screen,
SIGNAL text, keyboard/desk).

## 3. Generated artifacts

Retained under `docs/research/vector-synthesis/evidence/vs03r/generated/`:

- `direct/` — raw SVGs (terminal raw is rejected by the safe profile), PNG
  previews, terminal sanitised derivative;
- `constrained/` — three valid SVGs + previews;
- `operations/` — model JSON arrays, compiled SVGs, component maps, previews.

The contact sheet is `evidence/vs03r/contact-sheet.png`.

## 3b. Method limitation

The three generation sessions were **tool-using agent sessions**, not single-shot
completions. The model could inspect the workspace and write files. This is
valid for producing actual assets, but it is not a controlled single-response
prompt benchmark. Token counts and per-session wall time were not exposed.

## 4. Cost measurement

- Monetary cost: **$0.00** (free model route; no paid provider used).
- Token counts: **not exposed** by the subagent generation interface; do not
  invent them.
- Generation wall: not instrumented per session; artifacts and compile/render
  timings are retained. Compilation/rendering/benchmark wall is measured in
  `benchmark.json` and the production manifest.
- All compilation and preview rendering used the canonical `venv/`.

## 5. Session outcome notes

- Direct: returned three SVGs; soldier/engineer valid, terminal used
  `font-weight`/`letter-spacing` and required conservative attribute removal
  for preview only.
- Constrained: returned three SVGs and claimed safe-profile validation; the
  repository validator confirmed all three. Visual text clipping on the
  terminal remains.
- Operations: returned 40/41/38 operations for soldier/engineer/terminal;
  all three compiled and validated without repair.

No model output is treated as production-qualified. Raw outputs, repairs and
compiled artifacts are kept distinct.
