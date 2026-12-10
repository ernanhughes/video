# VH-08 — Results (recorded 2026-12-10)

Branch: `vh-08` (from merged `main@2fe86a2`). No new generative inference,
no checkpoint downloads, no training, no cross-repo imports. SAPI offline
voices (Zira/David) + numpy brown-noise bed + Blender reuse (Level-1 walk)
+ deterministic PIL assembly. `VIDEO_ALLOW_GENERATIVE` gate untouched;
Worker accounting/transport unchanged.

## 1. Narrative / spec (VH-08A)

`productions/awakening-v1/spec-v0.2.json`: same 7 shots and 30.0 s total as
frozen v0.1 (`spec.json` untouched), with per-shot animation directives and
the 4 dialogue lines carried over (s4 ×3, s6 ×1). Differences vs v0.1 are
additive (animation block + dialogue already in v0.1); no timing changed.
`spec.json` v0.1 remains the immutable benchmark reference.

## 2. Animated video (VH-08B)

`tools/vh08/assemble_v2.py` (deterministic, no inference) builds
`productions/awakening-v1/v2/project.json` (schema v0.3, 7 scenes, 30.0 s)
plus 19 digested assets and per-shot mixed WAVs, with a build-time
overflow abort (fired twice during development) instead of silent
truncation. Rendered via ffmpeg to `film-v2.mp4`, probed
1280×720@30 + audio, duration 30.000000 s. One frame per shot extracted
and inspected (`build/vh08/final-s*.png`).

| Shot | Dur | Animation (IR-native) | Verified |
|---|---|---|---|
| s1 | 4.0 | blinking cursor (opacity on IMAGE layer — the legal form), static panel | cursor dot visible on terminal; no text-opacity used |
| s2 | 3.0 | clean plate + Theo sprite slide x 90→160 + fade-in | grounded at y=335, no black box after alpha fix |
| s3 | 4.0 | Level-1 Blender walk (`build/vh07/level1/shot-baseline.mp4`), looped video layer | puppet mid-stride in frame |
| s4 | 8.0 | 3 dialogue captions sliding in (x 900→640, ease-out), timed to measured WAVs | 3 non-overlapping captions; timings 0.4/2.894/5.838 s |
| s5 | 4.0 | idle→pattern crossfade (opacity on image, 1.5–2.5 s) | pattern-B visible post-crossfade |
| s6 | 4.0 | slow reveal scale 1.05→1.0 (camera gesture, NOT a figure step — see §7) | single dialogue caption, no overlap |
| s7 | 3.0 | push-in scale 1.0→1.15 (matches spec) | terminal fills frame |

## 3. Speech and audio (VH-08 proposal items)

1. Speech manifest: dialogue lives in `spec-v0.2.json` per line
   {speaker, line}; SAPI WAVs reused from L0 (`s4-maya-0`, `s4-theo-1`,
   `s4-maya-2`, `s6-theo-3`; Zira/David, Rate=2). No neural TTS —
   Qwen3-TTS weights not cached, explicitly out of scope per proposal.
2. Voice config: Maya=Zira, Theo=David (established VH-07, unchanged).
3. Timeline: per-shot mixes (`s1-mix.wav` … `s7-mix.wav`, 22050 Hz mono):
   deterministic brown-noise bed (seed 7) + voice drops at measured
   offsets. Durations: s4 8.0 s bed+3 voices (rms 0.065/peak 0.637),
   s6 4.0 s bed+1 voice (peak 0.856), others bed-only (rms ~0.023–0.026).
   Dialogue verified present in s4/s6 windows by energy + listening spot
   check on the rendered MP4.
4. Lip sync: explicitly NOT done — heads are static drawings; captions
   carry the lines. No lip-sync claim is made.
5. Evaluation: automated — overflow abort at build time
   (`test_v2_dialogue_covered_by_audio`), audio-presence per dialogue
   shot, `validate` green; human — caption/timing read on frames.

## 4. Runtime bug found and fixed

`geq a='255*(expr)'` overwrote source alpha with global opacity:
transparent PNG regions (RGB 0,0,0) rendered as opaque black boxes
(reproduced with the Theo sprite). Fixed in `ffmpeg_renderer.py` via
split → alphaextract → animated gray mask (`p(X,Y)`-verified) →
alphamerge, which scales source alpha per frame instead of replacing it.
A follow-up `format=rgba` reassert was needed after scale/rotate (which
can drop the alpha plane; caught by the pre-existing opaque-video smoke
test). Regression cover: command-shape assertions (both renderer test
files) + pixel-level integration test (transparent margin stays
background, opaque content intact). Opaque inputs render identically
under both forms.

## 5. Continuity / world inspection (read-only, no imports)

`video continuity inspect --project v2/project.json --character CHAR-001`:
PASS (overall) with `unregistered-asset` notes on all 9 image layers —
expected: V2 assets are new programmatic plates/sprites, never registered
to CHAR-001. No identity verdict is claimed; CHAR-001 stays unqualified.
Writer film services were inventoried read-only for the VE-01/02/VE-04
handoff (BeatToShotCompiler, blocking, rig, camera, WorldState, RenderGuidance,
LiVER, animatic, speech manifest/timeline services); nothing imported,
nothing migrated. The seam is recorded in `VH-09-PROPOSAL.md`.

## 6. Production and retention

Committed: `spec-v0.2.json`, `v2/project.json`, `v2/build-manifest.json`
(now with per-shot layer/audio-event counts + 19 sha256 digests),
`v2/assets/` PNGs + mixed WAVs, `tools/vh08/assemble_v2.py`,
`tools/vh08/report.py`, `tests/test_v2_assembly.py` (7 tests),
renderer fix + 1 integration test + 2 assertion updates.
Git-ignored by policy (reproducible locally, not committed): `*.mp4`
(`film-v2.mp4`, `walk-s3.mp4` — the latter copied from
`build/vh07/level1/shot-baseline.mp4` by the assembler, which errors
clearly if the L1 clip is absent) and `build/vh08/` (compare sheet,
lab page, frames, logs). Reproduce:
`python tools/vh08/assemble_v2.py`
→ `video validate productions/awakening-v1/v2/project.json`
→ `video render productions/awakening-v1/v2/project.json -o …/film-v2.mp4 --renderer ffmpeg`
→ `python tools/vh08/report.py` (static lab page; per-shot frames via
ffmpeg `-ss`).

## 7. Known deviations (recorded, not hidden)

- s6 spec says figure step-back 40 px; implementation is a slow
  zoom-out gesture. Reason: Maya/Theo are baked into one panel (only
  Theo has a separate sprite), so independent figure translation is
  impossible without re-rigging. Documented as camera gesture.
- s2 sprite travel is screen-space (x 90→160); spec world coords
  (150→220) are the same doorway beat in a different frame. Beat
  preserved, units differ.
- Theo sprite is a minimal procedural stick (teal, no tablet/emblem),
  stylistically simpler than L0 panel figures. No identity match claimed.
- Captions sit in a fixed lower-third band; no occlusion handling.

## 8. Non-claims

No lip sync. No character-identity proof (CHAR-001 unqualified; arena
tie stands). No temporal-consistency metric beyond cut-boundary
persistence inherited from VH-07 (6/6) — V2 motion is programmed, not
measured. Qwen/Haar checks from VH-07 are not re-claimed for V2.

## 9. Tests

New: 7 V2 assembly tests (30 s total, ground position, cursor legality,
dialogue-audio cover, validate, manifest-vs-project digests, s6 single
caption) + 1 transparency integration test. Updated: 2 opacity-shape
assertions (base + portable renderers) for the alphamerge form.
Full default suite: **261 passed** (253 at VH-07 merge + 8 new),
33.4 s, slowest 10 reported per policy (timeouts/showcase/generate
dominate; no test >6 s except governance timeouts by design).
`docs/extract/` untouched (parallel VE track).

## 10. Acceptance verdict (per VH-08 proposal + §19)

- VH-08A narrative: PASS — v0.2 frozen, same beats/timing, rationale recorded.
- VH-08B animated video: PASS — validated 30 s A+V film, one frame per
  shot inspected, walk loop + captions + crossfade + gestures present,
  transparency fix verified at pixel level.
- VH-08C production: PASS — project + manifest + digests + mixer
  committed; ignored artifacts reproducible via documented commands;
  suite green (261).
- Speech items 1–3+5: DONE; item 4 (lip sync): DEFERRED by design.
- VH-09: PROPOSED (`docs/harness/VH-09-PROPOSAL.md`) — compiler seam
  defined, not built.
