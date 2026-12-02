# 16 — Final Programme Assessment (ANIME-01 objectives)

| Capability | Classification | Evidence |
| ---------- | -------------- | -------- |
| Programmable video production | **Demonstrated** | 9-scene VideoProject, FFmpeg/Remotion boundary preserved, 106 tests |
| Persistent characters | **Demonstrated** | Aria across 8 stages; identity carried by asset, not generation |
| Motion extraction and reuse | **Demonstrated with limitations** | MediaPipe→retarget (ANIME-03) reused as walk-sands; unmeasured multi-run bake variance; acting range narrow |
| Reusable environments | **Demonstrated** | cafe@v1 + versions; library with hashes |
| Character/object interactions | **Demonstrated with limitations** | Rigid attachment, staged reach; no natural grasp/physics; interaction semantics absent in generative arms |
| Cinematic continuity | **Demonstrated with limitations** | State/instance checks caught a real reset; pixel-level continuity not verified |
| Media provider integration | **Demonstrated (interface), deferred (provider)** | Guarded provider, replay/simulated; zero inference by policy; no qualified fast provider |
| Quality evaluation | **Demonstrated with limitations** | 11 checks, qualified on ~7 labelled cases + film; book detector added; artistic judgment not automated |
| Focused scene revision | **Demonstrated** | f08 state fix (detected), f06 framing fix; locality proven by hashes |
| Production knowledge | **Demonstrated (initial)** | 5→10 entries incl. film lessons; unranked, small |
| Asset versioning | **Demonstrated** | cup v1/v2, environment versions; additive only |
| Complete film production | **Demonstrated with limitations** | 32 s, 9 scenes, audio, titles, playable; prototype art, no dialogue |
| Artistic quality | **Not yet demonstrated** | Explicitly prototype-grade; CHARACTER-01/CINEMA-01 needed |
| Production automation | **Partial** | Scripted assets→shots→render→eval→assembly; manual screenplay/framing intent |

## What the programme established

A working studio loop: intent → structured production → deterministic render →
evaluation → bounded correction → assembly → retained knowledge, with
generation treated as an interchangeable, currently-optional component. Reuse
measurably reduced preparation (ANIME-07) and knowledge improved search
efficiency. Two independent defects were caught by instrumentation and fixed
locally without regenerating the film.

## What it did not establish

Professional appearance, autonomous direction, dialogue performance, natural
interaction, or reliability outside the café scene family. Those are the next
programme's work, not hidden gaps.
