# Agent inspection scores (NON-HUMAN evaluator — me, the agent)

Scales per `04-rubric.md`. VLM + human columns pending. Beat checklists:
S1 needs {Aria, cafe, table+cup+books, walking, front view};
S2 needs {Aria, desk, reach, cup attach/carry, release, mid shot};
S3 needs {hand, cup, books, close-up, placement}.

## Arm A (AnimateDiff, frozen prompts, 3/3 retries shown)

| Cand | art | ident | motion | instr | objcont | ctrl | econ | repro | notes |
| ---- | --- | ----- | ------ | ----- | ------- | ---- | ---- | ----- | ----- |
| A-S1 s7 | 1 | 0 | 1 | 0 (0/5 beats) | 1 | 2 | 4 | 3 | top-down pavement, tiny figures, no cafe/Aria |
| A-S1 s21 | 1 | 0 | 1 | 0 (0/5) | 0 | 2 | 4 | 3 | +character duplication |
| A-S1 s42 | 0 | 0 | 0 | 0 (0/5) | 0 | 2 | 4 | 3 | empty pavement, no subject at all |
| A-S2 s7 | 0 | 0 | 0 | 0 (0/6) | 0 | 2 | 4 | 3 | empty texture, zero beats |
| A-S2 s21 | 1 | 0 | 1 | 0 (0/6) | 1 | 2 | 4 | 3 | tiny figure, no desk/cup/interaction |
| A-S2 s42 | 1 | 0 | 1 | 0 (0/6) | 1 | 2 | 4 | 3 | same mode as s21 |
| A-S3 s7 | 0 | 0 | 0 | 0 (0/4) | 0 | 2 | 4 | 3 | floating head fragments, no hand/cup/desk |
| A-explore (UNSC... | — | — | — | — | — | — | — | — | not scored: post-freeze prompt, informative only |

## Arm B (B0/B1, from ANIME-04 evidence + B1 sheets)

| Cand | art | ident | motion | instr | objcont | ctrl | econ | repro |
| ---- | --- | ----- | ------ | ----- | ------- | ---- | ---- | ----- |
| B0 (W1–W3) | 2 | 4 | 2 | 5/4/4* | 3 | 4 | 5 | 4 |
| B1 (W1–W3) | 2 | 4 | 2 | 5/4/4* | 3 | 4 | 5 | 4 |

*S1 beats 5/5; S2 4/6 (reach staged not extracted — counted present with label); S3 4/4. Artistic 2 = prototype ceiling; identity 4 = exact asset reuse; econ 5 = ~25 s/shot local.

## Arm C (VACE, frozen prompts; fills as jobs land)

| Cand | art | ident | motion | instr | objcont | ctrl | econ | repro | notes |
| ---- | --- | ----- | ------ | ----- | ------- | ---- | ---- | ----- | ----- |
| C1-S1 | 3 | 3 | 3 | 3/5 | 2 | 2 | 2 | 3 | layout/costume/framing preserved; palette shifted; cup/books smudged; faces soft |
| C1-S2 | 3 | 3 | 3 | 2/6 | 1 | 2 | 2 | 3 | arm choreography transfers; cup never lifts — interaction semantics dropped |
| C1-S3 | 2 | 2 | 2 | 3/4 | 2 | 2 | 2 | 3 | closeup staging survives; heavy yellow grade; hand blobby but present |
| C2-S1 | 4 | 4 | 3 | 4/5 | 3 | 2 | 2 | 3 | masked restyle: bg pixel-stable (2.79), character upgraded, cup still static |
| C2-S2 | 2 | 2 | 3 | 2/6 | 1 | 2 | 1 | 3 | bg stable (2.99); gray-torso collapse on reach pose — shot-dependent quality |
| C2-S3 | 3 | 3 | 2 | 3/4 | 2 | 2 | 2 | 3 | closeup preserved; teal top intact; hand present; sharpest C frame |

## Arm D (billboard)

art 1 · ident 4 · motion 2 · instr 2/5 (walk only) · objcont 1 · ctrl 4 · econ 5 (15 s) · repro 4.

