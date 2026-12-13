# VP-02 — Interaction

## 1. The object interaction

The selected scene turns on an old envelope and a pen. The source has Sheila
write a list and fix the envelope to the fridge. VP-02 adds a bounded cinematic
adaptation: she hands the pen to Patrick, he writes the last line, and returns
the pen.

## 2. World state

The compiler records the canonical ownership transitions:

| Beat | Action | Object | Result |
|---|---|---|---|
| a03 | release Sheila → counter | paper-bag | on counter |
| a04a | pickup Sheila | envelope | held by Sheila |
| a04b | transfer Sheila → Patrick | pen | held by Patrick |
| a04c | release Sheila → fridge | envelope | on fridge |
| a04d | transfer Patrick → Sheila | pen | held by Sheila |

Final state: envelope on the fridge, pen held by Sheila, paper bag on the
counter.

Evidence: `productions/vp-02/interaction.json`.

## 3. Visible execution

The interaction is rendered in `shots/corrected/s11.mp4`, a close-up insert:

- 0–1 s: envelope on the counter;
- 1–3 s: Sheila writes the title and list;
- 3–4 s: pen moves from Sheila to Patrick;
- 4–5.6 s: Patrick writes the last line;
- 5.6–6.1 s: pen returns to Sheila;
- 6.1–6.5 s: Sheila lifts the envelope.

The s12 shot shows the envelope pinned to the fridge.

## 4. Honest limitation

The insert uses stylized hand shapes and a prop pen, not full-body hand IK or
physical contact simulation. It demonstrates visible object identity,
ownership, handoff and placement, but not force, grip or collision.

World state alone is not accepted as evidence of visible execution.

## 5. What is not claimed

- No physical contact or collision simulation.
- No finger articulation.
- No continuous 3D hand path.
- No claim that the object handoff is photoreal or natural.
- The envelope text is legible in the insert; it is not a substitute for the
  spoken dialogue.
