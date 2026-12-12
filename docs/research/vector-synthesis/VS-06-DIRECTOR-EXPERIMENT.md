# VS-06 — Model-assisted director experiment

## 1. Operational route

| Item | Value |
|---|---|
| Execution owner | Worker (`C:\Projects\worker`) |
| Model | `opencode/seaglass-alpha-free` |
| Backend / engine | `opencode` / `acpx` |
| Worker request | `wrq_db24074bafd706ce4b4bf4c79e1bba37` |
| Workspace | temporary empty directory |
| Elapsed | 84.13 s |
| Billed cost | not reported by Worker; free route; unknown |

The experiment used one production call. No other model was used for the film.
The deterministic film does not require the model to be rerun.

## 2. What the model received

The prompt contained only:

- the frozen seven-beat narrative summary;
- the two character identities and voice names;
- the exact four dialogue lines;
- supported cameras (`static`, `push_in`);
- supported motions (`none`, `walk`, `reach`, `turn`, `look`, `reaction`);
- seven named performance recipes;
- the autonomous-terminal causality rule;
- the strict JSON output schema.

The model was told not to invent dialogue, characters, objects or cameras.

## 3. Retained result

Files:

- `director/request.json`
- `director/worker-stdout.txt`
- `director/worker-stderr.txt`
- `director/proposal-raw.json`
- `director/result.json`
- `director/stills.json`
- `reports/director-proposal-stills.png`

The model produced seven single-beat shot groups, static cameras for beats
1–6 and a push-in for beat 7. It assigned performance recipes:

| Beat | Recipe |
|---|---|
| beat-1 | attentive_listening |
| beat-2 | attentive_listening |
| beat-3 | discovery |
| beat-4 | concern |
| beat-5 | discovery |
| beat-6 | concern |
| beat-7 | concern |

Motion: none, walk, walk, turn, look, reaction, none.
Pauses: 0.4/0.5/0.4/0.8 s on beats 4–7.

## 4. Validation

The existing `DirectorProposal` seam accepted the proposal:

- coverage: **1.0**
- all beats covered exactly once
- all cameras supported
- all motions supported
- all performance recipes known
- no invented character, object or dialogue field

Five **warnings** remain: beats 2–6 propose motions, but the minimal narrative
wedges used for validation do not carry typed action directives. The proposal
is therefore accepted at the direction level, not as an executable action plan.
The deterministic production supplies the typed walk/reaction actions.

Rejected or unsupported output would have been retained with diagnostics; no
correction was silently performed.

## 5. Rendered comparison

`reports/director-proposal-stills.png` compares the deterministic production
(top) with stills driven by the retained proposal (bottom) for s1, s3, s6 and
s7. The proposal stills use the actual rigs, environment, terminal states and
camera regions.

Important limits:

- these are stills, not a complete model-directed film;
- the 2D camera regions were held constant where the proposal matched the
  deterministic choices;
- pauses were not applied because the retained dialogue has fixed timing and
  clipping is forbidden;
- the model's s1 recipe omits the visible hand contact; the still comparison
  shows that difference rather than hiding it.

**VS-06G is therefore PARTIAL:** model execution and bounded validation passed;
a full model-directed alternate film was not delivered. There is no execution
blocker. The deterministic film remains the accepted production.

## 6. What this does and does not show

Shows:

- a free, operationally available route exists;
- the existing structured proposal validator can reject or accept a real
  model proposal;
- a model can produce a coherent seven-beat camera/performance selection with
  the actual capability inventory;
- the proposal and all validation evidence are retained.

Does not show:

- that the model's direction is better than the deterministic direction;
- that its performance choices are perceptually effective;
- that its motion suggestions are executable without additional typed actions;
- that it can direct a complete multi-actor film end to end.

No model-assisted direction is credited in the deterministic film's authorship.
