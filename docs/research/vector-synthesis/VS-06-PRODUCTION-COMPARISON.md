# VS-06 — Production comparisons

## 1. Delivered comparisons

| Comparison | Path | Duration | Notes |
|---|---|---|---|
| Original Awakening vs VS-06 | `reports/comparison-original-vs-vs06.mp4` | 30.0 s | matched duration, 640×360 each |
| VS-04 / VS-05 / VS-06 | `reports/comparison-vector.mp4` | 12.0 s | first 12 s of VS-06; not matched staging |
| VS-04 / VS-05 / VS-06 stills | `reports/comparison-vector-actors.png` | — | native staging, labelled |
| VS-06 contact sheet | `reports/contact-sheet.png` | — | 14 stills |
| Model proposal stills | `reports/director-proposal-stills.png` | — | deterministic vs model recipe choices |

The original Awakening production is `productions/awakening-v1/v2/film-v2.mp4`
(30.0 s); its storyboard is `level0/storyboard.mp4`. Both are retained.

## 2. Original vs VS-06

The comparison is matched in duration (30.0 s) and frame layout (side-by-side
640×360), but not in representation:

| Dimension | Original Awakening | VS-06 |
|---|---|---|
| Character source | stick-figure storyboard / panel composites | two generated vector cutouts |
| Animation | panel motion + simple figure overlays | articulated rig, IK, contact stepping |
| Dialogue | retained WAVs | the same retained WAVs |
| Staging | original panel framing | new lab/doorway/terminal compositions |
| Camera | panel crops | 2D crop/scale, one push-in |
| Resolution | 1280×720 | 1280×720 |

This is a representation comparison, not a controlled camera study. VS-06
visibly has actors and continuous motion where the original has storyboard
panels; it does not thereby prove better cinematic quality.

## 3. Vector actor comparison

VS-04 and VS-05 are shown at their native staging. VS-06 is also native.
Actor scale and terminal scale differ, so the image is not a matched-camera
comparison. The user's VS-05 acceptance note is retained: a larger character
can appear more expressive independently of rig improvements. A truly matched
comparison should normalise actor height and terminal scale; that is proposed
for VS-07, not claimed here.

## 4. What changed across vector stages

| Capability | VS-04 | VS-05 | VS-06 |
|---|---|---|---|
| Actors | 1 | 1 | 2 |
| Joints | 8 | 14 | 14 (two rigs) |
| IK contact | approximate | hand/screen residual 0 | Maya hand/screen residual 0 |
| Terminal causality | symbolic activation | contact-gated | **autonomous** (source-preserving) |
| Walking | in-place + translation | contact-constrained 4 s | entrance + approach, 0 px endpoint slide |
| Dialogue | one line | one line | four retained lines, two voices |
| Gaze | head only | independent pupils | independent pupils + two-character blocking |
| Emotion | one expression | three clips | two contrasting reactions in story |
| Production | 12 s, 3 shots | 12 s, 3 shots | 30 s, 7 shots |
| Reproducibility | repeated render | clean-clone rebuild | clean-clone rebuild |

## 5. Film Arena dimensions (proposal, not new infrastructure)

| Dimension | VS-06 evidence |
|---|---|
| Narrative | requirement ledger; all beats represented |
| Character identity | two persistent actors with distinct appearance/voice |
| Physical action | entrance, approach, contact, step-back; retreat approximate |
| Acting | authored concern vs concealed fear; unverified perception |
| Dialogue | exact lines, correct speakers, clear captions |
| Direction | seven shots, two-shot, insert, push-in; static coverage |
| Continuity | monotonic terminal states; positions tracked across cuts |
| Artistic quality | not qualified; cutout/environment limits |
| Economics | CPU/FFmpeg; free director call; no paid inference |
| Reproducibility | clean rebuild; retained proposal; 437 tests |

## 6. Honest comparison verdict

- **Original vs VS-06:** VS-06 is a complete narrative film with persistent
  actors and continuous performance; the original is a storyboard-derived film.
  The comparison is meaningful but not controlled.
- **VS-04/VS-05 vs VS-06:** VS-06 demonstrates two-actor blocking and a complete
  story, not necessarily better motion at matched scale.
- **Model vs deterministic:** only stills are compared. No model-directed film
  claim is made.

No comparison is used to assert an unmeasured artistic ranking.
