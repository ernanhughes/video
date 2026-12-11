# VS-03R — Actual model generation results

Canonical regression: **395 passed, 0 failed, 0 skipped**.

Recorded 2026-12-11. Model route `opencode/muse-ember-1.1-free` (free).
Nine cells generated: three assets × three approaches. No paid inference, no
Ollama, no new model download.

## 1. Matrix

| Asset | Approach | Safe SVG | Requirement coverage | Edit test | SVG bytes |
|---|---|---|---|---|---|
| soldier | direct | PASS | 1.0 | PASS, 0 outside | 5,155 |
| soldier | constrained | PASS | 1.0 | PASS, 0 outside | 6,384 |
| soldier | operations | PASS | 0.8 | PASS, 0 outside | 3,716 |
| engineer | direct | PASS | 1.0 | PASS, 0 outside | 5,511 |
| engineer | constrained | PASS | 1.0 | PASS, 0 outside | 7,009 |
| engineer | operations | PASS | 1.0 | PASS, 0 outside | 3,783 |
| terminal | direct | **FAIL** | 1.0 (raw ids) | not eligible | 5,212 |
| terminal | constrained | PASS | 1.0 | PASS, 0 outside | 8,137 |
| terminal | operations | PASS | 1.0 | PASS, 0 outside | 3,575 |

- **Technical validity:** 8/9 (direct terminal used unsupported
  `font-weight`/`letter-spacing`; a sanitised derivative exists for preview
  only, not a technical pass).
- **Requirement coverage:** 8 cells at 1.0; operations soldier 0.8 (helmet and
  boots are drawn but not separate named groups).
- **Edit locality:** every eligible cell (8) passed a bounded recolour with
  **zero out-of-scope component changes**.
- **Vector Arena:** invalid direct terminal ranks last in its asset set;
  technical validity gates as required. Structural scores are requirement
  coverage, not artistic quality.

## 2. Actual outputs

Contact sheet: `docs/research/vector-synthesis/evidence/vs03r/contact-sheet.png`.
Generated SVGs and previews: `evidence/vs03r/generated/{direct,constrained,operations}/`.
Arena records: `evidence/vs03r/arena/`; full metrics: `evidence/vs03r/benchmark.json`.

Visual review (manual, not independent):

- **Direct soldier:** attractive stylised soldier, but front-facing while the
  brief asked for a side view. Semantic mismatch.
- **Constrained soldier:** side view, green uniform, helmet, backpack, belt,
  boots and ground detail; strongest soldier.
- **Operations soldier:** side view with backpack/rifle; helmet/boots are
  merged into equipment groups, hence structural coverage 0.8.
- **Engineers:** all three readable, navy uniform and emblem present. Direct
  is soft/rounded; constrained is the most detailed; operations is flatter but
  clean.
- **Direct terminal:** raw unsafe, but the sanitised derivative is a strong
  monitor/keyboard composition with clear SIGNAL text.
- **Constrained terminal:** safe and detailed, but the screen text is clipped
  ("SIGNAE"/"READY" overlapping). A real semantic defect.
- **Operations terminal:** clear SIGNAL screen and keyboard; desk geometry is
  odd but valid.

## 3. Animated production from generated assets

`examples/harness/vector-generated/`:

- constrained engineer reused in both shots;
- independent badge rotation revision (bounded transform) on the second shot;
- terminal `lab` backdrop removed and screen state changed to "OK";
- programmed character translation in both shots;
- canonical `VideoProject`, `validate` OK;
- film: **6.000 s, 1280×720, 30 fps, 47,041 bytes**
  sha256 `e1900dbc0da09947b6a883cb081ee3de4d0cdba60773d77eb7abe166ccaa00d9`;
- contact sheet: `examples/harness/vector-generated/contact-sheet.png`.

The badge rotation is visually subtle; terminal/character staging is basic.
No articulated performance or audio is claimed.

## 4. Costs

| Item | Result |
|---|---|
| Model monetary cost | **$0.00** (free route) |
| Input/output tokens | not exposed by the generation interface; not fabricated |
| Model wall time | not instrumented per session |
| Compile/render/benchmark | measured in `benchmark.json`; production render 1.33 s |
| Peak local model runtime | VS-02R only; no local LLM used here |

Muse Spark 1.3 Contributor was available but **priced** in provider metadata
($0.10/$0.20 per M tokens), so it was not used under the no-paid-inference
rule. A free second model (`beam-contributor`) is available but was not
exercised in this bounded run.

## 5. Separate verdicts

| Area | Verdict |
|---|---|
| Direct SVG generation | **2/3 technically valid; visual result strong where valid** |
| Constrained SVG generation | **3/3 valid; best overall structure; one text-clipping defect** |
| Operation-based construction | **3/3 compiled/validated; most compact; lower structural coverage** |
| Semantic component usefulness | **PASS for direct/constrained; PARTIAL for operations** |
| Revision locality | **PASS, 8/8 eligible, zero outside changes** |
| Iterative correction | **NOT_EVALUATED** |
| Model economics | **free cost measured; token counts unavailable** |
| Animation readiness | **NOT_EVALUATED as rig; production uses static revisions** |
| Production integration | **PASS (technical)** |
| General graphical intelligence | **NOT CLAIMED** |

## 6. Limitations

- One model, one sample per cell; not a general capability benchmark.
- No independent human preference study.
- No token accounting; model latency per session not instrumented.
- Direct terminal required sanitisation and is not a raw pass.
- Constrained terminal text clipping is a visible defect.
- Operations are closed and valid but produce fewer semantic groups.
- Production has no audio and only simple programmatic motion.

## 7. Artifacts

- `docs/research/vector-synthesis/VS-03R-MODEL-RUNS.md`
- `docs/research/vector-synthesis/VS-03R-RESULTS.md` (this file)
- `docs/research/vector-synthesis/evidence/vs03r/`
- `examples/harness/vector-generated/`
- `tools/vs03r/benchmark.py`, `tools/vs03r/build_production.py`
- `tools/vs02n/sanitize_svg.py` and `VS-02N-RESULTS.md`
