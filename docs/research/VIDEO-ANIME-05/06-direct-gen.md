# 06 — Direct Generation Results (Arm A: AnimateDiff SD1.5, local)

## Candidates (all retained; retry budget spent as stated)

| Shot | Seeds | Outcome |
| ---- | ----- | ------- |
| A-S1 establish (24f) | 7, 21, 42 | top-down pavement, tiny figures / duplicated figure / empty pavement |
| A-S2 interaction (24f) | 7, 21, 42 | empty texture / tiny figure, no desk/cup/interaction |
| A-S3 closeup (24f) | 7 | floating head fragments on pavement |
| Explore (16f, post-freeze, UNSCORED) | 7 + shot-language prompt | indoor cafe + girl composed correctly; watermark-text artifacts |

7/7 frozen-prompt candidates miss the brief. Failure mode is systematic
(composition bias to top-down surveillance view + prompt neglect), not
seed noise — 3/3 identical-mode failures per shot exhaust the retry budget.

## Deterministic metrics (vs B1 reference, same-shot)

| Cand | identity_proxy↓ | flicker↓ | sharpness | drift HSV |
| ---- | --------------- | -------- | --------- | --------- |
| A-S1 | 0.754 | 0.0714 | 212.6 | [19.4, 17.4, 9.7] |
| A-S2 | 0.735 | 0.0712 | 174.5 | [5.0, 18.3, 10.1] |
| A-S3 | 0.710 | 0.0798 | 488.0 | [2.1, 18.5, 10.5] |
| B1-vs-B0 ref | 0.449 | 0.0039 | 81.5 | [0.2, 0.2, 0.3] |

Reading: identity distance ~0.7+ (wrong scene entirely), flicker ~18× B
(partly confounded: 8 fps source vs 24 fps — reported, not hidden),
sharpness higher (generative texture detail without coherence),
color drift an order of magnitude above B.

## Verdict: Arm A NOT QUALIFIED as a primary arm

Economics that almost redeems it: 24f/20 steps ≈ 2 min, 8.8 GB peak —
~40× cheaper than Wan per shot and genuinely iterable. But iteration speed
cannot fix compositional disobedience within the frozen prompt contract.
The post-freeze exploration shows the failure is promptable-around with
shot grammar ("eye-level medium shot") — a director-language finding for
ANIME-06, explicitly NOT counted toward Arm A.
