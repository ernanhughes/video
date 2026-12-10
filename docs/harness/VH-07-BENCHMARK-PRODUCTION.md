# VH-07 — Benchmark production (The Awakening, v0.1, frozen fixture)

`productions/awakening-v1/spec.json` + `level0/` (panels, dialogue WAVs,
project, MP4) + `conditioning/` (deterministic passes + manifests).
Record: 30.0 s, 7 shots, 2 characters (CHAR-001 reference + Theo placeholder),
4 dialogue lines (SAPI Zira/David, offline), terminal state machine
idle → self-updating → pattern-b, 7 continuity rules. Timing fitted to
measured speech (s2 3 s, s4 8 s; total preserved) — adjustment recorded,
not hidden. Level-0 MP4 is the immutable reference; Level-1 walk MP4 is
the first variant. Both probed (`ffprobe`: duration, streams, dims in the
run logs); dialogue verified present in the s4 window (22% non-silent,
max amplitude 23638); frames inspected against panels.
