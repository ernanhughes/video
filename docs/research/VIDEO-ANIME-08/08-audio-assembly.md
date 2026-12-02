# 08 — Audio and Final Assembly

## Audio (100% local, $0)

- Narration: Windows SAPI “Microsoft Zira Desktop”, 3 lines at 3.6 s / 13.6 s /
  21.4 s (durations 6.1 / 3.5 / 2.9 s). Off-screen; no lip-sync implied.
- Ambience: synthesized brown-noise room tone with slow swell (owned).
- SFX: synthesized footsteps (walk windows) and two book thuds (lift/place).
- Mix: narration 0.32 peak, ambience ≈0.06, sfx ≈0.5–0.7; final −27.8 dB mean,
  −6.5 dB peak (checked with volumedetect).
- Manifest: `.tools/anime08/audio/audio_manifest.json` (voice, lines, sources).
- Licensing: no external audio acquired; everything generated locally.

## Assembly

1. Canonical `VideoProject` (9 scenes, canvas 1280×720@24) built by
   `assemble_film.py`; titles are FFmpeg text layers, shots are video layers
   referencing `tools/anime08/media/*.mp4` copies.
2. `validate_project(..., probe_assets=True)` → **OK**.
3. FFmpeg renderer → `film_visuals.mp4` (32.0 s; titles rendered via drawtext).
4. FFmpeg mux with the audio track → `The_Forgotten_Book.mp4`
   (H.264 1280×720@24 + AAC 160 kb/s, 1,083,603 bytes, sha `366b97ec…`).

Remotion was available in principle but its node_modules are absent; titles
are deterministic drawtext, so Remotion was not required. Recorded, not hidden.
