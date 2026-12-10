# VH-09 — Narrative-to-film compiler results (recorded 2026-12-10)

Compiler freeze commit: `26df7ea4f0dc58976dae84bfbbb515aa1fe0289a`
(`VH-09: reusable narrative-to-film compiler (freeze point) + tests`).
Compiler version: `vh09-0.1`. The unseen narrative below was added **after**
that commit; no compiler or CLI source changed for it.

## 1. What was built

`src/video_harness/compiler.py` + `src/video_cli/compile.py`:

```text
NarrativeExport (versioned JSON contract)
    -> beat grouping / shot planning
    -> measured speech synthesis (provider interface)
    -> timed VideoProject (captions, panels, audio)
    -> deterministic asset digests + build manifest
    -> optional FFmpeg render
```

Properties enforced by the compiler and its tests:

- No production-specific IDs, character counts, shot timings or dialogue
  allocations. `plan_shots()` derives shots from beat order and kind.
- Dialogue is never truncated: shot duration is `lead + measured speech +
  tail`; a line that exceeds `--max-shot-s` or the caption budget raises
  `CompileError` before any project is written.
- Speech is measured from the produced audio with `ffprobe`, not estimated
  from text.
- Provider interfaces (`SpeechProvider`, `PanelProvider`) keep model/TTS
  implementation replaceable; the compiler imports no Writer internals.
- Deterministic manifests: same inputs produce byte-identical project,
  manifest and assets (verified with real SAPI speech below).

## 2. Production B — previously unseen narrative

`productions/unseen-ledger-v1/narrative.json`
sha256 `38bfa6dd86aefb3adf535ef39115414c6e902664924c8c96f4dd26125a38563c`.

Two characters (Mira/Zira, Soren/David), rain-shelter scene, movement,
a paper ledger/page exchanged across a bench, explicit emotional intent
(suspicion yielding to cautious trust, a lie told gently, patience as
promise).

Compile command (frozen compiler):

```powershell
python -m video_cli.main compile film \
  --narrative productions/unseen-ledger-v1/narrative.json \
  --out productions/unseen-ledger-v1/compiled --speech sapi
```

Result:

- 7 shots, 19.707 s total, 4 dialogue lines with measured durations
  (2.270 s, 1.704 s, 1.964 s, …), captions and per-line voice audio.
- Project + manifest + 15 assets retained under
  `productions/unseen-ledger-v1/compiled/`
  (project `a251df76…`, manifest `04ea1bd6…`, 444 KB).
- `video validate`: OK.

Determinism: compiling twice with real SAPI produced byte-identical
`project.json`, `build-manifest.json` and all 15 assets. Rendering from
both compiled copies produced byte-identical films:
`1eec6a3d7e11700ab231a302df9d0ebba39f5d49d43365ba56702715d1c779e3`.

Retained replay: rendering the retained compiled production reproduced the
same film hash. Media probe: 19.700 s, 1280×720, 30 fps, video + audio,
629,509 bytes.

## 3. Production A — frozen Awakening benchmark

`tools/vh09/from_spec.py` converts `spec-v0.2.json` into a
`NarrativeExport`, deliberately **discarding all spec timings**. The
frozen spec and V2 production were not modified.

Compile result (same compiler, no code changes):

- 8 shots, 25.343 s, all four dialogue lines present and measured
  (Maya: “The terminal started updating itself.” / Theo: “Nothing is
  scheduled. Show me.” / Maya: “There is no log.” / Theo: “Step back from
  the desk.”).
- `video validate`: OK; rendered 25.333 s, 1280×720, 30 fps with audio.

Known gap: timing parity with the hand-authored 7-shot VH-08 timeline is
**not** achieved (25.3 s vs 30.0 s). VH-08 grouped three dialogue lines into
one 8 s shot; the compiler currently emits one dialogue turn per caption
slot (as proposed), plus generic action grouping. Production A therefore
demonstrates *narrative-contract compilation through the same implementation*,
not benchmark timing reproduction. This is recorded as an open VH-09
acceptance item, not claimed as parity.

## 4. Tests

`tests/test_compiler.py` (12 tests): timed/contiguous project, byte
determinism, overflow refusal (shot and caption), unknown speaker,
dialogue-beat validation, a second structurally different narrative through
the same code, generic shot grouping, CLI JSON + render with audio/video
probe, bad-narrative rejection, and a Windows-only SAPI measurement test.

Full suite at freeze: **333 passed, 0 failed, 0 skipped** in 49.8 s
(`venv/`, Python 3.13.15, NumPy 2.5.5).

## 5. Limitations / non-claims

- Panels are deterministic template paintings; there is no layout model,
  character identity proof, lip-sync or object physics. Action beats and
  emotional intent are represented in the narrative/manifest and in panel
  labelling, not simulated performance.
- The compiler does not yet import Writer runtime code; it consumes the
  versioned `NarrativeExport` contract. A Writer-side exporter remains to be
  wired.
- Production A timing parity is open (see §3).
- No generative inference was used; `VIDEO_ALLOW_GENERATIVE` gate untouched.
- VH-10 has not been started.

## 6. Reviewer acceptance mapping

| Requirement | Status |
|---|---|
| Compile unseen narrative without compiler edits | PASS (`unseen-ledger-v1`) |
| Both productions through one general implementation | PASS (Awakening + unseen, same frozen compiler) |
| No scene-specific IDs / fixed character count | PASS (no `s1`/Awakening constants in compiler; two heterogeneous narratives tested) |
| No Writer runtime imports | PASS (contract-only) |
| Measured speech durations | PASS (ffprobe-measured SAPI WAVs) |
| No silent dialogue truncation | PASS (overflow raises before writing project) |
| Deterministic replay | PASS (byte-identical project/manifest/assets/film) |
| Frozen Awakening benchmark untouched | PASS (`spec-v0.2.json`, `v2/` unchanged) |
| Awakening timing parity | OPEN (25.3 s vs 30.0 s; documented) |
