# VS-02R — Benchmark results

Executed 2026-12-11 on the RTX 2060 via WSL2, BF16, 1024×1024 global path,
pinned checkpoint `b6398465…`, reviewed local code. Four conversions were
run (budget: five). No paid service; no FP16 fallback needed.

## 1. Runs

| Corpus item | Status | Load s | Infer s | Peak GPU MiB | Raw bytes | Safe profile |
|---|---|---|---|---|---|---|
| simple soldier | succeeded | 15.04 | 44.59 | 11,851 | 3,525 | **PASS** |
| editorial soldier | succeeded | 14.04 | 13.27 | 11,868 | 964 | **PASS** |
| CHAR-001 Jeveration reference | succeeded (model), **asset rejected** | 7.57 | 229.64 | 11,837 | 18,118 | **FAIL** |
| simple soldier repeat | succeeded | 31.77 | 55.19 | 11,700 | 3,525 | **PASS** |

All XML documents were well-formed. The CHAR-001 output contained an
unsupported `<pattern>` element, `patternUnits`, duplicate ids and a
recursive local reference; it was **not rendered** and not promoted.

## 2. Visual fidelity (automated basic measures)

Source raster is composited on white and resized to 512; generated preview
is rendered at 512. Metrics are not an independent artistic review.

| Item | MAE (0–255) | Foreground mask IoU | Source fg px | Generated fg px |
|---|---|---|---|---|
| simple soldier | 3.43 | 0.9149 | 9,365 | 8,802 |
| editorial soldier | 4.13 | 0.8222 | 9,750 | 8,262 |
| CHAR-001 | not rendered | not rendered | — | — |

Visual inspection: the simple soldier reconstruction preserves pose,
helmet, backpack, belt, boots and green palette, but simplifies the figure.
The editorial soldier reconstruction is recognisably a figure but loses the
arms/side details and separates the head/helmet visually. CHAR-001 could not
be inspected as a safe asset.

## 3. Structural metrics

| Item | Elements | Paths | Path commands | Groups | Semantic ids | Depth | Bytes |
|---|---|---|---|---|---|---|---|
| simple soldier | 38 | 27 | 136 | 9 | 9 | 3 | 3,525 |
| editorial soldier | 13 | 7 | 37 | 5 | 5 | 3 | 964 |
| CHAR-001 (raw) | 216 | 119 | 440 | 10 | 24 | 4 | 18,118 |

The simple output used meaningful group ids: `background`, `ground-shadow`,
`legs`, `torso`, `utility-belt`, `neck-and-head`, `helmet`, `backpack`,
`boots`. The editorial output used `background`, `body`, `body-shadow`,
`head`, `arm-contours`.

## 4. Editability (simple soldier)

Component map over all nine real group ids validated against the exact source
digest. Three bounded revisions were applied sequentially:

| Revision | Result | Structural diff |
|---|---|---|
| recolour torso `#3A5F8A` | PASS | 1 element |
| hide backpack | PASS | 1 element |
| rotate legs −8° | PASS | 1 element |

Locality: **3/3 successful, 0 changes outside the selected component**
(ancestors allowed). Revised SVGs and 512 previews are retained.

The editorial output was not revision-tested; visual structure is weaker and
the arms are not separately grouped.

## 5. Jeveration → vector

CHAR-001 is an existing Jeveration raster. The conversion produced a
well-formed but unsafe SVG: `<pattern>`, duplicate ids and recursion. Under
the accepted profile it is not a production asset. No visual-fidelity claim
is made for this path. This is a **failure retained**, not a success story.

## 6. Economics

Reproducibility: rerunning the simple soldier produced a **byte-identical**
raw SVG (`a55a14ca7fcb5b435844f7dd5ffa041f2dfcd0c1129ff2cdd8359f8c7b0a64c7`),
despite different load/inference times. Local only; no financial cost.
Wall times: 63.3 s, 32.3 s, 241.3 s, 107.9 s. Peak
occupancy ~11.8 GB; cleanup returned to baseline within the lease tolerance.
Three of five budgeted conversions were used.

## 7. Verdict

Local execution: **PASS**. Technical SVG validity: **2/3 accepted, 1/3
rejected**. Visual fidelity: **moderate for the simple icon, weak for the
editorial icon, not evaluated for CHAR-001**. Structural editability: **PASS
for the simple icon**. Semantic recovery: **partial** (see the dedicated
document). Production qualification: **NOT GRANTED**.
