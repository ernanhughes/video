# VP-02 — Compiler

## 1. Narrative compilation

`productions/vp-02/narrative.json` was compiled through the generic
NarrativeExport → VideoProject pipeline with:

- 1280×720, 24 fps;
- natural timing policy;
- one dialogue turn per shot;
- maximum shot 12 s;
- actual retained VP-02 dialogue WAVs through a mapped speech provider.

Output:

- `productions/vp-02/compiled/project.json`
- `productions/vp-02/compiled/film-panel.mp4`
- **18 shots**, **81.647 s**, H.264 + AAC
- SHA-256 `d83c6af6…e39572`
- `compiled/compiler.json`
- `compiled/film-panel.batches.json`
- `compiled/film-panel-rebuild.mp4` — byte-identical rebuild (19.11 s)

The panel animatic is a generic compiler artifact, not the selected vector
production.

## 2. Caption repair

The first compile exposed a real caption bug: dialogue containing an
apostrophe (`You're`) broke FFmpeg `drawtext` quoting and produced
`No such filter: '0.35'`.

The renderer now writes every text layer to a UTF-8 `textfile=` and passes the
file path to `drawtext`. This handles apostrophes, colons and long captions
without filtergraph quoting. The repair is covered by
`tests/test_portable_ffmpeg_renderer.py`.

## 3. World-state validation

The compiler validated the prop sequence:

- paper bag released to the counter;
- envelope picked up by Sheila and released to the fridge;
- pen transferred Sheila → Patrick → Sheila.

The compiled staging manifest records the transitions. The selected vector film
renders the visible pen/envelope insert separately; world state alone is not
treated as visual evidence.

## 4. What is not claimed

- The panel animatic is not the final film.
- The compiler's 18-shot/81.6 s plan is not the director's 12-shot/74 s plan.
- Compiler success does not establish artistic quality or natural acting.
