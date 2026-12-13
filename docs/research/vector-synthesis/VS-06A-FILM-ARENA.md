# VS-06A — Film Arena

The Film Arena is a comparison/review layer over existing candidate media, not
a new database or application.

## 1. Playable candidates

| ID | Candidate | File |
|---|---|---|
| V1 | Accepted VS-06 | `candidates/v1-accepted.mp4` |
| V2 | Direction | `candidates/v2-direction/film.mp4` |
| V3 | Performance | `candidates/v3-performance/film.mp4` |
| V4 | Art/compositing | `candidates/v4-art/film.mp4` |
| V5 | Combined | `candidates/v5-combined/film.mp4` |
| V6 | Model-directed | `candidates/v6-model-directed/film.mp4` |

Main report: `reports/report.html`  
Contact sheet: `reports/candidate-contact-sheet.png`  
Matched comparisons: `reports/comparison-v*.mp4`.

## 2. Candidate metadata

Every candidate exposes:

- actual film and SHA-256;
- changed components and isolation notes;
- specifications/traces where produced;
- technical validation;
- narrative/dialogue retention;
- known defects;
- build time;
- model cost (V6: retained free proposal; no new call).

The candidate manifest is `candidates.json`; the defect ledger is
`defects.json`; attribution is `attribution.json`.

## 3. Blind review package

`review/review.html` contains six copies labelled Candidate A–F. The mapping is
retained separately in `review/blind-map.json` and is not shown on the review
page. The page asks about story comprehension, character distinction, dialogue,
acting, interaction, attractiveness, pacing, preference and distractions.

No observer was available. Human preference and emotional perception are
therefore **NOT_EVALUATED**, not fabricated.

## 4. What the Arena does not do

- no unsupported global quality score;
- no automatic claim that a candidate with more cuts or prettier grade is
  better;
- no substitution of a vision model for a human observer;
- no hidden candidate identity on the review page.

## 5. Technical observations

- V2 has the largest visible change among isolated candidates (coverage).
- V3 changes acting channels but remains visually subtle in a wide shot.
- V4 changes atmosphere without changing geometry.
- V5 combines the largest changes and carries the most risk of over-processing.
- V6 is the only complete model-directed film, but its model omitted contact
  and uses concern rather than concealed fear.

These are observations, not a ranking.
