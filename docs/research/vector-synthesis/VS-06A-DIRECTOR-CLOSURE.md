# VS-06A — Director closure and model-directed film

## 1. Retained proposal

No new model call was required. The retained free proposal is:

- model: `opencode/seaglass-alpha-free`
- Worker request: `wrq_db24074bafd706ce4b4bf4c79e1bba37`
- proposal: `productions/awakening-vector-v1/director/proposal-raw.json`
- original execution: 84.13 s, no billed cost reported.

## 2. Warning diagnosis

The five warnings were not model failures. They arose because the proposal's
`motion_by_beat` values were not translated into the existing typed
`ActionDirective` representation used by the validator/compiler.

| Beat | Proposal motion | Resolved typed action |
|---|---|---|
| beat-2 | walk | `walk`, actor theo |
| beat-3 | walk | `walk`, actor theo |
| beat-4 | turn | `turn`, actor maya, target theo |
| beat-5 | look | `look`, actor maya, object terminal |
| beat-6 | reaction | `reaction`, actor theo, target maya |

The typed narrative is retained at
`productions/awakening-vector-v1a/narrative/typed-narrative.json`; the closure
report is `director/closure.json`.

Result:

- proposal accepted;
- **0 warnings**;
- typed action coverage **5/5**;
- unsupported instructions: none;
- camera coverage 7/7;
- performance recipe coverage 7/7;
- pauses 4/4;
- model-originated decisions executed.

## 3. Execution in V6

V6 (`candidates/v6-model-directed/film.mp4`, 30 s) executes:

- static cameras for beats 1–6, push-in for beat 7;
- model recipes: attentive, attentive, discovery, concern, discovery, concern,
  concern;
- pauses:
  - beat-4 0.4 s: dialogue starts shift to 0.9/3.6/6.55 s;
  - beat-5 0.5 s: terminal holds updating until 1.3 s;
  - beat-6 0.4 s: Theo line starts at 1.1 s;
  - beat-7 0.8 s: push-in starts at 0.8 s;
- typed look: a short Maya glance at the terminal before the insert;
- no contact in beat 1, because the model chose attentive listening, not a
  press.

Authored substitutions (recorded, not credited to the model):

- typed `ActionDirective` records are software representation;
- walk trajectories, gaze coordinates and cut mechanics are software;
- dialogue and narrative facts remain frozen/retained.

## 4. What this demonstrates

- The model understood the seven-beat narrative and proposed a coherent
  camera/motion/performance plan.
- The validator refused the earlier *representation*, not the decisions.
- With typed actions, the same proposal is executable and produces a complete
  film.
- The model's decision to omit contact is visible in V6; it was not silently
  replaced with the deterministic contact.

## 5. What it does not demonstrate

- that model direction is better than deterministic direction;
- that the model can author detailed action parameters or dialogue;
- that the model's performance recipes are perceptually effective;
- that the model can direct a high-resolution native camera pipeline.

Human preference is **NOT_EVALUATED**. The complete V6 film is retained.
