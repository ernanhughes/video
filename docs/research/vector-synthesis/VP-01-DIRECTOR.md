# VP-01 — Director

## 1. Setup

The director experiment used one free Worker call to
`opencode/mimo-v2.6-flash-free` through the OpenCode/ACPX backend. The prompt
contained:

- the frozen 15-line narrative;
- the two character descriptions;
- the corridor and window;
- the actual supported actor, motion, camera and audio capabilities;
- the unsupported operations;
- the target 72–84 second runtime;
- a required structured JSON schema.

Request: `productions/vp-01/director/request.json`.  
Raw result: `productions/vp-01/director/result.json`.  
Resolved actions: `productions/vp-01/director/resolved.json`.

## 2. Result

- Worker exit: 0.
- Elapsed: 90.27 s.
- Work request: `wrq_0e6f7db4be1eb73ed0d677391622b3d1`.
- Raw structured output valid: **yes**.
- Shots: **11**.
- Proposed total: **82.0 s**.
- Unsupported actions in the proposal: **0**.

The model proposed a wide entry, a Julia medium, a two-shot, Volker and Julia
closes, a push-in on Julia’s long explanation, a Volker turn, a wider two-shot,
a medium over Julia’s edge, a final Volker close and a wide exit.

## 3. Execution

All proposed actions resolved to existing capabilities:

| Proposal action | Resolved capability |
|---|---|
| stop | idle + settle |
| look | gaze/head channels |
| reaction | performance recipe overlay |
| turn | head/torso/foot pivot approximation |
| walk | contact-constrained forward walk |
| none | no action |

The director’s shot durations and dialogue assignments were executed. Local
dialogue starts were authored to fit each line with pauses; the model did not
specify exact start times.

## 4. Authored substitutions

- **s4:** the proposal asked for a Volker close, then Julia’s “Contact.” on a
  cut back. The execution uses a micro-cut inside s4 from Volker to Julia.
- **s9:** the proposal asked for an over-Julia’s-shoulder medium. No back-view
  actor art exists. The execution uses a medium on Volker with Julia at the
  frame edge.
- **s11:** the proposal asked for Volker to walk out of frame. The execution
  uses a faster contact walk and a cut to Julia after he clears the frame.

These are recorded as execution substitutions, not model decisions. The s8
two-shot also remains tighter than the proposal’s “slightly wider” note: the
actors’ arms overlap at the frame centre, and no lateral restaging was
implemented because that would require a new stepping/blocking mechanism. This
is a retained limitation, not a model failure.

## 5. Unsupported requests

The model explicitly listed five requests it could not execute:

- ambient lecture-hall murmur or audio other than the fixed dialogue;
- cloth, hair or suit movement during the walk;
- visible offscreen students;
- true depth separation for Julia’s half-step;
- literal room ownership as a spatial effect.

They were retained and not silently implemented.

## 6. Assessment

This is an actual executable model-originated shot plan. It is not evidence
that the model understands the scene emotionally. The model’s performance
notes are intentions; perceived emotion is **NOT_EVALUATED**. The result does
show that capability grounding produced a valid, executable plan without a
scene-specific translator.
