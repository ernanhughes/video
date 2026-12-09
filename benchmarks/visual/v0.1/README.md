# Visual benchmark corpus v0.1

Reusable benchmark cases for image-model comparison. Every model runs
against the same `cases.json` — cases are never edited to favour a model.

- `cases.json` — versioned inputs (committed): prompt, required/prohibited
  properties, intended composition, evaluation rubric.
- `outputs/<model-id>/` — generated images per model (gitignored).
- Execution evidence lives in `runs/` (receipts indexed in `receipts.jsonl`).

Run: `video models benchmark jeveration-local --all --authorize`
(requires `VIDEO_ALLOW_GENERATIVE=1`).
