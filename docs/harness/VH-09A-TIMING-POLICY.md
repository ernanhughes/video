# VH-09A — Cinematic timing policy

## 1. Implemented policies

`CompileOptions.timing_policy` with reusable parameters (no production IDs
and no hard-coded Awakening duration):

| Policy | Lead/tail | Min dialogue | Pause between turns | Reaction hold | Behaviour |
|---|---|---|---|---|---|
| compact | 0.15 / 0.20 s | 1.2 s | 0.05 s | 0 s | minimum practical |
| natural | 0.35 / 0.45 s | 2.0 s | 0.25 s | 0 s | speech + natural pauses |
| dramatic | 0.50 / 0.70 s | 2.5 s | 0.60 s | 0.9 s | deliberate holds on intent-bearing beats |
| fixed | natural | natural | natural | 0 s | explicit target runtime |
| director-specified | — | — | — | — | **NOT_EVALUATED** (proposal seam exists; no model run) |

Additional controls: `dialogue_turns_per_shot` (multiple dialogue turns per
shot), `pause_between_turns_s`, `reaction_hold_s`, `target_duration_s`,
`max_shot_s`, `actions_per_shot`.

Measured speech remains a hard lower bound: shot duration is
`lead + Σ measured speech + pauses + tail + reaction/hold`.
If a requested target is shorter than this minimum, compilation raises
`CompileError` with the minimum duration; dialogue is never clipped or
silently sped up.

## 2. Multi-turn dialogue

Consecutive dialogue beats can share a shot (`--dialogue-turns-per-shot N`).
Each line keeps its own measured audio layer and caption, scheduled
sequentially with the configured pause. Captions are non-overlapping and
all source lines are preserved.

## 3. Awakening comparison (benchmark untouched)

Narrative derived from `spec-v0.2.json` by `tools/vh09/from_spec.py` with
all hand-authored timings discarded. Same frozen compiler, no
production-specific branches.

| Case | Policy | Turns/shot | Shots | Duration | Diagnostics |
|---|---|---|---|---|---|
| A (VH-09 baseline) | natural | 1 | 8 | 25.343 s | none |
| B (natural multi-turn) | natural | 3 | 6 | 24.243 s | none |
| C (fixed target) | fixed | 3 | 6 | **30.000 s** | `timing_target_met` |

All four Awakening dialogue lines are present in A, B and C with measured
audio and captions. C reaches 30.0 s by adding non-speech hold distributed
across shots; no line is clipped. Machine-readable evidence:
`vh09a-evidence/timing-comparison.json` and `awakening-*-manifest.json`.

The original hand-authored 30.0 s is therefore reproducible as one legitimate
policy outcome without hard-coding it. The 25.3 s and 24.2 s variants are
also legitimate interpretations: the compiler is not required to reproduce
the manual shot grouping unless a target or director instruction requests it.

## 4. Comparison notes

- Case A preserved VH-09 behaviour exactly (8 shots, 25.343 s), demonstrating
  backward compatibility.
- Case B groups consecutive dialogue turns; fewer lead/tail transitions make
  it shorter than A despite identical speech.
- Case C demonstrates target-duration control independent of source timing.
- Reaction holds apply to beats carrying `emotional_intent` under the
  dramatic policy; they do not fabricate performance, only time.

## 5. Remaining gap

Director-specified timing (explicit per-beat pauses/camera choices supplied
by a reasoning model) is not executed because no suitable authorized model
is available. The validator seam is implemented and tested
(`VH-09A-DIRECTOR-EXPERIMENT.md`), but the compilation path accepts only the
deterministic policy fields above.

## 6. Verdict

Cinematic timing policy: **PASS within deterministic policies**.
Model-directed timing: **NOT_EVALUATED**.
