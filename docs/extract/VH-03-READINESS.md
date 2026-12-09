# VH-03 Readiness — is the proposal still valid given VH-02 evidence?

Verdict: **yes, the proposal stands, and its premises are now measured
rather than assumed.** VH-02 confirmed every load-bearing number in
`VH-03-PROPOSAL.md`. VH-03 work has begun on branch `vh-03` but is
**uncommitted and unaccepted** — nothing below counts as VH-03 evidence
until it is run, receipted, and reviewed.

## 1. Proposal premises vs VH-02 measurements

| Proposal claim | VH-02 measurement | Source |
|---|---|---|
| One Jeveration cold load holds ~11.9 GB; two residents implausible | Peak total GPU 11 897–11 969 MB from 863–1487 MB baselines across 12 successful cold loads | `VH-02-RESOURCE-PROFILE.md`; `runs/receipts.jsonl` (12 succeeded runs); registry `resources` notes |
| Every image pays 60–150 s reload (t2i class) | t2i 60–116 s (8 runs); style/anime 127 s; hed 151 s; depth 110 s; dense-3task 675 s | `VH-02-RESULTS.md` attempts table; `VH-02-RESOURCE-PROFILE.md` |
| Scheduling must be eviction-based, not packing-based | Single inference retains ~10.5 GB of 12 GB; per-PID attribution unavailable (WDDM), totals are upper bounds | `VH-02-RESOURCE-PROFILE.md` §§1–2 |
| Keyframes + deterministic animation are load-bearing (240 keyframes × ~90 s ≈ 6 h/film) | Consistent with measured 60–116 s t2i walls; calculator itself not built | `VH-03-PROPOSAL.md` §3 item 5; no calculator code observed |
| Residency experiment justified iff it removes most of the reload | No warm-inference number exists yet — correct adoption criterion, still unmeasured | `VH-02-RESULTS.md` "No warm inference" |

No proposal premise was contradicted. The "measure, don't assume" rule from
the VH-02 spec held: load/inference split is still unobservable via CLI,
host peak is still unmeasured (no psutil), per-PID GPU stays unknown on
this driver.

## 2. Residency: what exists (WIP, uncommitted on `vh-03`)

- `src/video_models/resident.py` — `PersistentWorker`: stdio JSON-lines
  client (handshake with readiness deadline, correlated request/response,
  `ping`/`shutdown`, timeout terminates the tree via `execution._kill_tree`).
  No inference in this process; supervision only. **Uncommitted.**
- `tools/vh03/jeveration_worker.py` — resident worker (WP-B): holds the
  pipeline across sequential `t2i`/`i2i`/`dense`/`ping`/`shutdown` ops;
  per-request authorization (`"authorize": true` AND
  `VIDEO_ALLOW_GENERATIVE=1` in the worker env, never retained). Docstring
  states the gate design; **never executed in this audit.**
- `tools/vh03/residency_session.py` — WP-C driver: handshake → ping →
  1 initial t2i → 4 warm t2i → same-seed repeat → ping → shutdown, lease
  held throughout, transcript to `build/vh03/residency/<session>.json`.
  **No session output was inspected in this audit** (not observed on disk;
  do not claim it ran).
- `tools/vh03/measure_stages.py` — WP-A probe: separates startup / imports /
  pipeline construction / synchronized inference / decode / shutdown, with
  Win32 host-memory counters (no third-party deps). Answers "load vs
  inference?" — the exact split VH-02 could not observe. **Unreviewed.**
- `src/video_harness/leases.py` — WP-D exclusive GPU lease manager
  (file-based `gpu.json`, heartbeat TTL 120 s, stale reclaim by owner-PID
  liveness, `check_capacity` refuses on unmeasurable or insufficient free
  memory, never kills unrelated processes). Failure-logic tests in
  `tests/test_leases.py` pass (see baseline audit §5). **Uncommitted.**
- `tests/test_resident_worker.py` — fixture-worker supervision tests
  (handshake, ping, startup/request timeouts, shutdown); fake worker stands
  in, no model/GPU. Pass in focused run. **Uncommitted.**

Net: the residency transport (persistent worker + lease) is **structured
but unproven** — no warm-inference wall, no eviction-with-verified-release
sequence, no load ledger has been produced yet.

## 3. Provider routing: not built

No capability→adapter router code was observed. `video generate --model`
selects the adapter explicitly today (`_build_adapter` supports
`jeveration` only). Proposal item 4 (budget-aware routing with explicit
refusal) has no implementation, committed or otherwise. The `check`
dimensions (`installation`/`checkpoint`/`adapter`/`inference`/
`authorization`) are the inputs routing will consume — they exist and pass
(`video models check` semantics in `src/video_cli/models.py`), but the
router itself is future work.

## 4. Cost inputs: present, calculator absent

Available measured inputs: per-task cold walls + peak totals (§1);
baselines 863–1487 MB; cleanup-verified release after every run (13/13
receipts `cleanup_verified=true` — including the failed JEV-07 attempt).
Missing: load vs inference split (WP-A aims at this), warm marginal cost
(WP-B/C), evict/load cycle cost, host memory, any dollar figures
(`Cost.dollars` stays 0.0 — local-only hardware, correct). The
film-arithmetic calculator (proposal item 5, ±25 % acceptance bar) has no
code observed.

## 5. Second resident: candidates present, adapter absent

- Present locally (discovery notes, `CAPABILITY-INVENTORY.md` §
  installations; hub revisions not re-listed in this audit):
  Wan2.1-T2V-1.3B (+VACE-1.3B) for video, Qwen2.5-VL-3B(-Instruct) for
  vision evaluation, plus SD1.5 / AnimateDiff adapter / Qwen3.5-4B /
  Qwen3-TTS / CLIP ViT-L/14 in cache.
- `tools/vh03/vl_observe.py` (WP-F) is a **blind one-shot observation**
  tool (neutral prompt, no rubric/benchmark context) — methodology-first,
  not an adapter. No Qwen-VL or Wan adapter exists in `src/video_models/`.
- Proposal acceptance ("two qualified specialists cooperate in one
  production") is therefore untouched; correctly so, pending residency proof.

## 6. Acceptance risks for VH-03

1. **Warm win unmeasured.** Adopt-persistent-worker-iff-measured-faster is
   the right gate; until WP-C runs with receipts, the subprocess path
   remains the only qualified transport (`ADAPTER_CONTRACT.md` fallback).
2. **Same WDDM accounting limits apply to residency.** Totals stay upper
   bounds; WP-A's framework counters + Win32 host memory are new, unreviewed
   measurement code — treat first numbers as provisional.
3. **Persistent-process failure modes are new surface**: worker hang, death
   mid-batch, half-loaded pipeline, lease held by dead owner. Fixture tests
   cover supervision paths only; real-GPU behavior (OOM, 675 s dense while
   resident, cooldown interaction) is untested.
4. **Lease manager is single-machine, file-based, uncommitted.**
   Heartbeat TTL (120 s) vs 60–675 s inference walls: a long dense run must
   heartbeat or be declared stale — check the interaction before acceptance.
   Stale reclaim depends on owner-PID liveness, which the execution module
   itself notes can mislead when venv launchers respawn interpreters
   (`execution.py` caveat); apply the same skepticism to lease PIDs.
5. **Gate continuity.** The worker's per-request authorization design is
   sound on paper; CLI wiring for the resident path was not observed — the
   `GuardedProvider` + `--authorize` + env-var shape must cover it, with
   receipts carrying `authorized_by` as today, before any resident run
   counts as evidence.
6. **Unqualified capabilities must not anchor VH-03.** ghibli/watercolor/
   colorize are implemented but unexercised and unqualified; dense semantic
   accuracy is NOT_EVALUATED (maps only "sane", `VH-02-QUALIFICATION.md`);
   structure adherence is human-reviewed, not metric. The cooperating-pair
   demo should rest on `owner_demonstrated` capabilities only.
7. **Cooldown/no-warm-inference discipline persists.** Until WP-B/C, every
   planned batch (VH-06 search, VH-07 keyframes, VH-11 film) must still
   budget full cold loads — the ~6 h/30 s-film figure stands.

## 7. Safe parallel work vs blockers (VE mapping input)

The VE-01…VE-08 definitions themselves are **not in the inspected paths**
(unknown to this audit — no mapping table is asserted). Stated purely in
Video terms, against VH-03…VH-15:

- **Safe now (no inference, no VRAM, no VH-03 dependency):** VH-04 scene
  planning integration (library recipes → `materialize()`, catalogue
  growth); VH-05 SVG/geometry assets (`tools/svg01` pipeline) and Blender
  shot tooling (`tools/anime02–04`, all CPU/Blender-side, no model VRAM);
  VH-09 compiler design (IR-neutral, text-side); VH-10 studio read-only
  inspection (`runs inspect`, `video show`); VH-12 attribution groundwork
  on the 13 existing receipts (fix evidence-ref coarseness noted in
  `VH-BASELINE-AUDIT.md` §3 item 5); VH-14 corpus curation from existing
  receipts/benchmarks.
- **Blocked on VH-03 outcomes:** anything needing warm inference or a
  second resident — VH-06 batch search economics, VH-07 video-model
  keyframes/interpolation, VH-08 audio production with model judgment,
  VH-11 benchmark film at scale, and the VH-03 calculator itself.
- **Hard constraints carried forward regardless:** 12 GB VRAM → one ~11 GB
  resident at a time, eviction-based scheduling, verified GPU release
  between residents, cooldown on unverified cleanup, no warm inference
  until WP-B/C measured, dense accuracy NOT_EVALUATED, and the
  `VIDEO_ALLOW_GENERATIVE=1` + explicit-authorization gate on every
  inference route including residents.
