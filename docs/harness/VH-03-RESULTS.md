# VH-03 — Results (recorded 2026-12-09)

Branch: `vh-03` (from `main@b01155d`, VH-02 merged after review).
Authorization: `VIDEO_ALLOW_GENERATIVE=1` + explicit `--authorize`
throughout. No paid inference, no downloads, no upstream modifications.

## WP-A: load vs inference (measured, synchronized CUDA)

Cold one-shot t2i: startup+imports 1.7 s, pipeline import 1.4 s,
**construct/load/transfer 34.9 s, inference 38.6 s**, serialize 0.05 s
(end-to-end 76.7 s). Load ≈ inference — a persistent resident saves the
~38 s load (~45% per image), not a multiple. 60-image batch: cold ≈ 82 min,
warm ≈ 46 min (both dominated by inference, which must fall separately).

Framework memory after load 14.3 GB allocated (max 14.5 GB after inference);
host RAM consumed during load ~5.3 GB. nvidia-smi board total peaks ~11.9 GB
— the two instruments disagree and both are recorded (open gap).

## WP-B/C: persistent residency (wp-c-01 + wp-c-02)

Handshake load 37–41 s; 13 sequential warm inferences at 39–52 s each;
memory stable 15.4–15.7 GB (no leak); clean shutdown + verified release
both sessions. **Warm repeat digest == one-shot JEV-01 digest,
byte-identical** — the persistent path produces equivalent output despite
the upstream autotune warning. Protocol bugs found and fixed: stdout
pollution by library chatter; venv launcher PID ≠ worker PID (track both,
kill both trees); relative-path assumptions.

## WP-D: lease manager

Exclusive file lease, atomic create, staleness recovery (dead PID or
120 s heartbeat TTL), capacity gate refusing with explanation. Tested with
fixtures (8 tests). Used by both residency sessions (acquire → heartbeat →
release, verified free afterwards via `models leases`).

## WP-E/F/G: vision evaluator

Qwen2.5-VL-3B local copy verified (config resolves, 7.2 GB shards present,
transformers 5.24 compatible, video-venv runnable). Blind observation +
deterministic alignment; 8-case eval corpus (5 synthetic + 3 naturalistic,
2 held out). Results: counts correct when people present (1, 1, 2),
abstention on empties (consistent, honest), object hallucination on blank
(tree/sky), vocabulary mismatches on attributes ("terminal" vs "monitors",
"blue uniform" vs "shirt"), never a fabricated count. Per-call ~22–36 s
cold, ~8.8 GB peak. Full analysis: `VH-03-VISION-QUALIFICATION.md`.

## WP-H/I/K/L: multi-model loop + arena + demo

`arena-bench001-v1`: 4 Jeveration candidates (seeds 21–24) → 4 blind
observations → deterministic alignment → advisory ranking → human accept.
Ranking tied 0.43 (only prohibited-absent passes): literal substring
alignment cannot express the spec's phrasing — machine counts right, human
selects on emblem detail. Decision recorded with rationale (`candidates
accept`, WARNING-free since assessed). Comparison sheet, 9.5 s demo MP4
(1280×720@30, probed, both frames verified against source assets),
`examples/harness/multi-model-demo/`.

## Qualification changes

- `qwen-vl-local`: adapter `qwen_vl` 0.1, digests verified, global
  `adapter_integrated`, `vision.semantic_evaluation` owner_demonstrated
  (12 successful observations, eval + arena evidence).
- Held-out: nat-bench004, nat-sunflower-s1 (never observed).

## Failure modes

Cooldown false-positive risk: 512 MiB tolerance vs ±800 MiB system drift —
conservative by design (blocks retry, never false-verifies); batch runner
retries once after 75 s. Registry transient (entry briefly unreadable,
self-resolved, file always correct) — noted, not explained; watch item.
`QwenVLAdapter` constructor missing checkpoint params (fixed + tested).
Worker save-path ndarray bug (fixed, re-validated in wp-c-02).

## Tests

Full suite at record time: see final report (VH-00/01/02 batteries plus
17 VH-03 tests: leases 4, resident 4, vision 9, arena 4, candidates 3,
costs 3 — plus evaluate/assess paths covered via CLI tests).
