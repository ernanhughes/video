# 10 — Limitations (honest, load-bearing)

1. **Monocular depth.** z-noise flows into limb directions; EMA + holds contain it but do not remove it. Side/back views minimize the damage; frontal nuanced acting would need more.
2. **Occlusion holds.** The far arm froze for ~2/3 of the window (documented, counted, visible as stillness — preferable to hallucination, inferior to true capture).
3. **No head pitch/gaze.** Rejected the nose proxy after it produced a 30° phantom hunch; head follows spine. Talking/looking shots need another sensor story (ANIME-05+).
4. **No foot lock.** Slide unmeasured-uncorrected; acceptable for a stroll test, blocker for dance/fight (foot-contact solver = ANIME-04 scope candidate).
5. **Single gait, slow.** One step + return in 3 s. Running, stairs, sitting, gesturing untested.
6. **Hips pinned.** Torso lean lives entirely in spine; pelvic list/tilt not mapped.
7. **Root scale assumed.** ±0.55 m span chosen for framing/speed; hips-normalized landmarks carry no metric scale. A calibrated camera or known-height subject would make this measured.
8. **Chirality trust.** Anatomical L/R mapping accepted from MediaPipe labels; mirror-swap would render equally plausibly for symmetric gait. Phase correspondence verified numerically instead.
