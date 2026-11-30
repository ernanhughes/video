# 07 — Production Knowledge Log

Durable, inspectable record of accepted/rejected decisions from this stage
(the seed of ANIME-07's library; no database introduced).

| id | decision | evidence | status |
| -- | -------- | -------- | ------ |
| K-001 | Full-body shots require a framing check in full_body mode; close-ups declare partial | S2 defect caught, S3 correctly skipped | accepted |
| K-002 | Camera pull-back (−1.1 m) resolves S2 crop without other changes | framing 0.0→0.0125, cup/presence held | accepted |
| K-003 | Search scoring ranks render-worthiness, not beauty | 200-budget max == 12-budget max | accepted |
| K-004 | Preview 640×360 before full 1280×720 for candidates | 11 s vs 57 s for same decision | accepted |
| K-005 | Generative finishing (C2) cannot be evaluated for object-state; route state shots to structured only | ANIME-05 C1-S2/C2-S2 | accepted |
| K-006 | VLM raw scores not admissible without calibration | ANIME-05 agreement MAE ≥1.2 | accepted |
| K-007 | Replay/simulated providers are development-only; never counted as inference evidence | provider tests + labels | accepted |

Format is deliberately simple JSON-able prose; promotion to versioned assets
happens in ANIME-07.
