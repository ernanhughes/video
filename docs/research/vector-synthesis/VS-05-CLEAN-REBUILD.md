# VS-05 — Clean-workspace rebuild evidence

Recorded 2026-12-11. This closes the VS-04 gap where repeat rendering was
mistaken for a clean rebuild.

## 1. Method

The VS-05 implementation was committed, then cloned into an empty temporary
directory:

```powershell
git clone C:\Projects\video C:\Users\ernan\AppData\Local\Temp\opencode\vs05-clean2
cd C:\Users\ernan\AppData\Local\Temp\opencode\vs05-clean2
$env:PYTHONPATH = "$PWD\src"
C:\Projects\video\venv\Scripts\python.exe tools\vs05\rebuild_clean.py
```

The clone starts at commit `4af9763`, with a clean working tree
(`clean_before_build: true`). It contains only committed files: no prior frame
directories, no generated terminal PNGs, no film, no SAPI compiler scratch.

The rebuild runs, in order:

1. `build_rig_v2.py` — reconstructs the rig and component map from the
   committed source engineer SVG;
2. `build_performance.py` — reconstructs terminal revisions, shots, the
   contact-constrained walk and the 12 s film;
3. `emotions.py` — reconstructs the three emotional clips, contact sheet and
   comparison.

It then compares hashes read from the committed manifests before the rebuild
with the hashes produced in the clone.

## 2. Result

| Check | Expected = produced |
|---|---|
| Rig SVG SHA-256 | **PASS** (`c2525521…6634a5`) |
| Final film SHA-256 | **PASS** (`21aa4df8…20c85f`) |
| Walk SHA-256 | **PASS** (`4ca3097f…9a1a9b`) |
| Contact gate frame | **PASS** (102) |
| Per-frame trace SHA-256 | **PASS** (`92fab4e7…70c353`) |
| Comparison SHA-256 | **PASS** (`a9ede767…25513d`) |
| Excited clip SHA-256 | **PASS** (`a3ee0c75…e36f`) |
| Frightened clip SHA-256 | **PASS** (`2289858b…a568`) |
| Concealed clip SHA-256 | **PASS** (`2472f73d…fff4`) |

Overall verdict: **PASS**. Report:
`examples/harness/vector-actor/v2/clean-rebuild.json`.

## 3. Dirty files after rebuild

`git status` in the clone after rebuilding lists:

```
M v2/assets/rig-v2-components.json
M v2/assets/rig-v2.json
M v2/emotions/manifest.json
M v2/emotions/performance-spec.json
M v2/manifest.json
M v2/rig-v2-build.json
```

These are **not media changes**:

- `rig-v2.json` and `rig-v2-build.json` parse equal to the committed JSON;
  the dirty state is the clone's CRLF checkout versus the build's LF writer.
- `performance-spec.json` differs only in `generation_wall_s` /
  `encode_wall_s` values.
- `manifest.json` differs in wall-clock timing fields (and line endings).
- The rig SVG, film, walk, comparison and all three clips are byte-identical,
  as the check table shows.

The build intentionally keeps generated frames under gitignored `frames/`
directories; they are not inputs and are not part of the rebuild evidence.

## 4. What this proves / does not prove

Proves:

- the committed source artwork, rig definition, performance code and voice WAV
  are sufficient to rebuild every committed media artifact;
- the build does not depend on the main workspace's `build/` directory, local
  frame caches, or an uncommitted terminal asset;
- deterministic SVG evaluation and FFmpeg encoding reproduce the same bytes in
  a different working directory.

Does not prove:

- reproducibility on a different machine/toolchain version (same Windows
  host, same FFmpeg, same venv were used);
- network/model independence beyond VS-05's actual inputs (no model runs were
  involved);
- that a human observer would judge the result differently.

## 5. Regression

- Full suite: **418 passed**.
- Canonical project validation: `OK`.
- Film probe: 12.000 s, 1280×720, 30 fps, audio.
