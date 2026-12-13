# VS-07 — Director generalisation

## 1. Purpose

VS-06A closed five known warnings by mapping the retained Awakening proposal to
`ActionDirective`. VS-07 tests whether that resolution vocabulary works on a
small frozen set of previously unused instructions, including invalid ones.

## 2. Held-out set

`productions/awakening-hybrid-v1/director/generalisation.json`:

| Case | Expected | Result |
|---|---|---|
| supported walk | accept | accepted |
| supported look at terminal | accept | accepted |
| supported reaction | accept | accepted |
| ambiguous motion “cross-thoughtfully” | reject | rejected |
| unsupported flight | reject | rejected |
| nonexistent actor “ghost” | reject | rejected |
| nonexistent object “moon” | reject | rejected |
| unsupported camera “orbit” | reject | rejected |
| conflicting timed actions | reject | rejected |

Summary: **3/3 valid accepted, 6/6 invalid rejected**.

## 3. Mechanism

- known actors: maya, theo;
- known objects: terminal, doorway-east, service-tablet;
- supported motions: walk, turn, look, reach, reaction, pickup, release;
- existing `DirectorProposal` validator enforces beats, camera and motion
  capability;
- a generic resolver rejects unknown actors/objects and conflicting actions
  before execution.

No authored action is silently substituted for a rejected model instruction.

## 4. Limits

- The set is small and authored for this check; it is not a statistical
  generalisation study.
- The conflict rule is a simple simultaneous-action check, not a full temporal
  planner.
- No new model proposal was generated; the check is about the execution
  contract, not model intelligence.

## 5. Verdict

**PASS for held-out contract behavior; not a generalisation proof.**
