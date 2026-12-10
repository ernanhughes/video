# VH-09A — Bounded director experiment

## 1. Availability check

`config/models.json` contains exactly:

- `jeveration-local` — image generation adapter;
- `qwen-vl-local` — blind visual observation adapter.

No authorized reasoning/LLM endpoint or director adapter is registered.
No paid inference, download or external API was used. A vision observer is
not a director and was not stretched into one.

**Model-assisted direction: NOT_EVALUATED.**

## 2. Seam implemented

`src/video_harness/director.py` defines the structured contract a future
director model would produce:

```json
{
  "version": "0.1",
  "shot_groups": [["beat-1", "beat-2"], ["beat-3"]],
  "camera_by_beat": {"beat-1": "static", "beat-3": "push_in"},
  "motion_by_beat": {"beat-1": "walk", "beat-3": "none"},
  "pauses_s": {"beat-2": 0.4},
  "reaction_beat_ids": ["beat-3"],
  "rationale": "..."
}
```

`validate_director_proposal(narrative, proposal)` rejects or warns before
any production decision is accepted:

| Rule | Behaviour |
|---|---|
| Every source beat covered exactly once | missing/duplicate/unknown beat → error |
| Camera choice available | only `static`, `push_in`; otherwise error |
| Motion choice available | `none/walk/reach/turn/look/reaction`; otherwise error |
| Motion on a beat with no typed source action | warning; nothing would execute |
| Pause bounds | `0 <= pause <= 5 s`, known beat; otherwise error |
| Reaction references | must be a known beat |

The validator communicates the capability inventory to a prospective model
by rejection: proposals cannot invent cameras, motions or beats.

Tests in `tests/test_compiler_v09a.py` cover acceptance, missing/duplicate
beats, unsupported camera/motion, invalid pauses and the no-source-action
warning.

## 3. What is not claimed

- No director model made decisions.
- No deterministic shot grouping is relabelled as "intelligence".
- No model proposals are retained because none were generated.
- No human artistic comparison was invented.

## 4. Consequence

The deterministic compiler baseline remains the production path. A future
director pass must supply a validated `DirectorProposal`; until then its
verdict stays **NOT_EVALUATED**, not "passed by default".

## 5. Verdict

Model-assisted direction: **NOT_EVALUATED**.
Proposal validation seam: **PASS (tested with fixtures only)**.
