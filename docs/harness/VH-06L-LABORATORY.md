# VH-06L — Visual Laboratory (separate-agent task, starter included)

Scope decision: VH-06 delivers a static HTML inspection report
(`tools/vh06/report.py` → `build/vh04/lab-report.html` equivalent under
`build/vh06/`). It covers models, character, components, arena sets,
paired comparisons, corrected measurements, and video provenance —
read-only over retained JSONs, no inference, no framework.

The interactive laboratory (live placement editing, per-shot correction
previews, experiment dashboards) is explicitly out of scope for the VH-06
implementation branch. Starter contract for the lab agent:

- Read `arena/*.json`, `characters/*.json`, `characters/components/*.json`,
  `runs/receipts.jsonl`, `build/vh*/identity-bench.json`,
  `build/vh*/emblem-*.json`.
- Never mutate canonical assets; preview-before-apply on any editing.
- No inference on page open; no new services without approval.
- Coordinate on `video_harness/characters.py`, `arena.py`,
  `components.py` schemas — changes need VH-06-side review.
