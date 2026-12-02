# 06 — Knowledge-Guided Search

12 candidates per method, same scoring function (geometric projection of the
FK skeleton + beat anchors), same seed. Random = uniform 3.6–5.8 m distance,
1.35–2.05 m height, 35–65 mm lens. Knowledge = K-CAM-001 ranges (4.7–5.2 m,
1.65–1.95 m, 45–55 mm, look-at 0.88–0.98, lateral ±0.15).

| Metric | Random | Knowledge |
| ------ | ------ | --------- |
| Mean score | 0.219 | **0.902** |
| Top score | 1.0 | 1.0 |
| Suitable (≥0.8) | 58.3% | **75.0%** |
| Unsuitable (<0.4) | 41.7% | **0%** |

Both winners rendered (640×360, 48f, matte): 0 check failures; framing margins
0.108 (random) vs 0.056 (knowledge) — both acceptable, knowledge winner is
tighter but valid.

## Reading

Prior knowledge removes wasted candidates (no unsuitable configs at all) and
raises average quality; it does not raise the ceiling here because the space
is dense — consistent with ANIME-06's finding. The value is fewer dead ends
per batch, i.e. cheaper iteration at equal budget. Budget was not increased.
