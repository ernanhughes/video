# VIDEO-PHASE-04 — Quality benchmark

Status: **DEFINED — no human assessment has been executed.**

## 1. Purpose

Provide a repeatable way to judge whether Phase 04 work improves the experience
of watching a film, without collapsing independent dimensions into a single
unsupported score.

The benchmark separates technical correctness, perceptual craft and audience
response. A passing test or a pixel difference is not evidence of a better film.

## 2. Dimensions

| ID | Dimension | Question | Primary evidence | VP-02 baseline |
|---|---|---|---|---|
| Q1 | Narrative fidelity | Are the source events, dialogue and causal order preserved? | Source ledger, protected checks | PASS, 13 lines |
| Q2 | Character appearance | Do characters look intentional and free of distracting artifacts? | Matched stills/clips, observer report | NOT_EVALUATED |
| Q3 | Character identity | Is each character recognisably the same across shots and views? | View/rig evidence, observer report | Technically validated; NOT_EVALUATED perceptually |
| Q4 | Motion | Is movement planted, continuous and free of slide/penetration? | Motion traces, matched clips | Contact-constrained; NOT_EVALUATED perceptually |
| Q5 | Facial performance | Do expressions and mouth motion support the line? | Channel traces, matched clips | 13/13 mouth checks; NOT_EVALUATED perceptually |
| Q6 | Voice | Is speech intelligible, natural, consistent and dramatically useful? | WAV review, listening report | SAPI clear; naturalness NOT_EVALUATED |
| Q7 | Dialogue clarity | Can the words and speaker be followed? | Listening report, mix data | NOT_EVALUATED |
| Q8 | Cinematic direction | Do framing, coverage and cutting serve the story? | Shot list, observer report | 12 shots; NOT_EVALUATED perceptually |
| Q9 | Environment quality | Does the world feel designed, coherent and inhabited? | Stills/clips, observer report | New kitchen; NOT_EVALUATED perceptually |
| Q10 | Spatial continuity | Do positions, eyelines, props and light remain coherent? | Continuity review | Deterministic checks only |
| Q11 | Interaction | Can the audience follow who does what to which object? | Interaction ledger plus clip | 5 transitions; NOT_EVALUATED perceptually |
| Q12 | Compositing | Are layers, shadows and foreground/background integrated? | Frame inspection | Bounded 2D; NOT_EVALUATED perceptually |
| Q13 | Temporal stability | Is there flicker, popping, drift or frame inconsistency? | Frame-difference/SSIM analysis, observer report | NOT_EVALUATED |
| Q14 | Audience understanding | What happened, who are the characters, what did they feel? | Blind observer responses | NOT_EVALUATED |
| Q15 | Artistic preference | Which candidate would you watch/publish, and why? | Blind pairwise choice | NOT_EVALUATED |
| Q16 | Economics | What did the work cost in time, reuse and resources? | Phase resource ledger | VP-02: ~1,260 s measured specialist work |

**No global quality score is permitted.** Report each dimension separately and
state NOT_EVALUATED where no evidence exists.

## 3. Evidence classes

### Class A — deterministic

- Media probe: codec, resolution, frame rate, duration, audio.
- Protected-information checks.
- Source/excerpt digests.
- Rig and view validation.
- Motion traces: slide, penetration, endpoint error.
- World-state transitions.
- Recomposition digest and selected-clip SSIM.
- Canonical regression.

Class A can prove correctness, not quality.

### Class B — model-assisted observation

Only after VI-01B/VI-02 qualification:

- frame or bounded-clip observation;
- defect discovery;
- component attribution;
- correction feasibility.

A text-only model must never be recorded as having watched a film.

### Class C — human observation

Required for Q2, Q6, Q7, Q8, Q9, Q11, Q12, Q14 and Q15. Record observer type
(owner, independent, unfamiliar), date, stimulus, mapping and verbatim responses.
Owner and independent assessments are stored separately.

## 4. Matched comparison protocol

1. Freeze the stimulus set and digests before showing anything.
2. Where possible, use the same actor, action, framing, lighting and duration.
3. Randomise candidate order with a recorded seed.
4. Keep the mapping hidden until responses are recorded.
5. Show complete films for audience questions; show matched clips for component
   questions.
6. Do not tell observers the intended emotion before asking what they perceived.
7. Record "I don't know" and "did not notice" as valid responses.
8. Retain rejected and failed candidates.
9. Do not edit responses to fit the intended result.
10. Store raw responses before summarising.

## 5. Blind review questions

For a complete film:

1. Describe what happened in your own words.
2. Who were the characters, and what did you understand about their
   relationship?
3. What did you believe each character was feeling, and when did it change?
4. What was visually distracting?
5. Were the voices convincing? Could you follow every line?
6. Was the pacing effective? Where did your attention drop?
7. Did the interaction read clearly? Who held the pen, and where did the
   envelope end up?
8. Would you continue watching? Why or why not?
9. What is the single biggest thing preventing this from feeling finished?

For a matched component pair:

1. Which version looks more convincing, and why?
2. What specifically changed?
3. Which defects remain?
4. Would either version be acceptable in a finished film?

## 6. VP-02 baseline review package

Stimuli already retained:

- `productions/vp-02/film-initial.mp4`
- `productions/vp-02/film-corrected.mp4`
- `productions/vp-02/review/review.html` (blind candidate A/B)
- `productions/vp-02/reports/blind-map.json` (do not expose before scoring)
- `productions/vp-02/reports/contact-sheet.png`
- `productions/vp-02/reports/initial-vs-corrected.png`

Status: **NOT_EVALUATED**. No observer has completed the package.

## 7. Workstream-specific benchmarks

### VM-02

Freeze one actor and eight actions: neutral, arm raise, reach, elbow bend,
walk, backward step, head orientation, speaking gesture. Compare rigid,
deformable and mesh-assisted pathways with matched framing. Measure gaps,
silhouette continuity, joint continuity, pose artifacts, identity preservation,
view flexibility, editability, render cost and preparation effort. Human
visual assessment or NOT_EVALUATED.

### VA-01

Use exact retained lines from Awakening, The Corridor and VP-02 across neutral,
concern, surprise, controlled anger, hesitation, restraint, questioning and
extended technical dialogue. Measure intelligibility, voice consistency,
pronunciation, naturalness, emotional interpretation, timing accuracy and mouth
synchronisation separately. Same-line emotional comparisons must preserve the
words. Human listening assessment or NOT_EVALUATED.

### VART-01

Compare new environments against primitive baselines for geometric correctness,
actor integration, style consistency, contact shadows, reuse count, preparation
effort and render cost. Artistic preference only with observers.

### VR-01

Compare full versus incremental rebuild for four bounded changes: one
expression, one camera, one shared prop, one shared actor appearance. Verify
output equivalence and measure invalidated/reused artifacts and wall time.
Savings are not quality improvements.

### VP-03

Use the full benchmark. A 30-second pilot must be reviewed before the complete
film. Pilot questions cover comprehension, character, emotion, voice, visual
distraction, pacing and continuation intent.

## 8. Reporting rules

- State evidence class for every claim.
- Distinguish measured, observed and asserted.
- Report negative and null results.
- Do not call a correction an improvement without observer or explicit
  component evidence.
- Do not use test counts as quality evidence.
- Retain raw media and raw responses.
- If no observer is available, write **NOT_EVALUATED**. Never fabricate
  artistic qualification.
