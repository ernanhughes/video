# VS-06 — Narrative requirement ledger

Source: `productions/awakening-vector-v1/narrative/source-spec-v0.2.json`
(SHA-256 `ca5737bd…5701fce`). The frozen Awakening v0.2 narrative remains
authoritative. Writer owns literary truth; this production only depicts it.

Machine-readable ledger:
`productions/awakening-vector-v1/narrative/requirements.json`.

## 1. Coverage

| ID | Source requirement | Depiction | Verdict |
|---|---|---|---|
| RQ-01 | Maya works at the terminal in the lab | Maya stands at the terminal, idle/contact | PASS (standing adaptation) |
| RQ-02 | Terminal begins updating autonomously | `idle → self-updating` at s1 2.2 s | PASS |
| RQ-03 | Theo enters through east doorway with tablet | Theo walks from doorway x=105 to x=275; tablet attached | PASS |
| RQ-04 | Theo crosses to the terminal | Theo walks to x=396.5 and stops | PASS |
| RQ-05 | Three dialogue lines | exact four source lines retained, including line 4 in s6 | PASS |
| RQ-06 | Speaker attribution | Zira/David voices, captions, exclusive speaker mouth | PASS authored |
| RQ-07 | Display changes pattern twice | `idle → self-updating → pattern-b` | PASS |
| RQ-08 | Change is autonomous | no contact gate; Maya contact ends before change | PASS |
| RQ-09 | Both step back | bounded 34 px root retreat | PARTIAL |
| RQ-10 | Theo: “Step back from the desk.” | exact audio + caption | PASS |
| RQ-11 | Both react | Maya concern, Theo concealed fear | authored only |
| RQ-12 | Camera moves closer to screen | 2D crop push-in 1.0→1.2 | PASS bounded |
| RQ-13 | Pattern holds | pattern-b through final frame | PASS |
| RQ-14 | Two distinguishable persistent actors | Maya + derived Theo | PASS |
| RQ-15 | Persistent lab with doorway/terminal/ground | vector lab asset, fixed world positions | PASS |

## 2. Exact dialogue

| Speaker | Text | Global start | Duration |
|---|---|---|---|
| Maya | The terminal started updating itself. | 11.50 s | 2.244 s |
| Theo | Nothing is scheduled. Show me. | 14.20 s | 2.694 s |
| Maya | There is no log. | 17.15 s | 1.434 s |
| Theo | Step back from the desk. | 22.70 s | 1.771 s |

No dialogue was added, removed or reworded.

## 3. Necessary adaptations

| Adaptation | Reason | Recorded |
|---|---|---|
| Maya stands rather than sits | the accepted rig has no seated state; work-at-terminal is preserved | yes |
| 3/4/4/8/3/4/4 durations replace 4/4/4/5/4/4/5 | 8.14 s of retained dialogue would be clipped by a 5 s exchange; total remains 30 s | yes |
| Terminal labels “IDLE”, “UPDATING”, “PATTERN B” | derived from the source terminal states; not new dialogue | yes |
| No hand-caused terminal transition | source says the terminal updates itself; causality preserved | yes |
| No door-slide animation | doorway is open; Theo moves through it | yes |

## 4. Unsupported or approximated requirements

- **Seated posture**: approximated by standing at the terminal.
- **Physical desktop/terminal contact**: visual intersection only.
- **Retreat**: bounded translation; not contact-constrained foot IK.
- **Emotional perception**: authored, not measured.
- **Door movement**: actor movement through an open doorway, not a sliding door.
- **Final revelation**: visual pattern hold and push-in; no new explanatory
  dialogue was invented.
- **True 3D camera**: all compositions are 2D crop/scale.

## 5. Ordering and continuity

- Maya is present from s1 to s7.
- Theo is absent in s1, enters in s2, remains through s7.
- Terminal state is monotonic: idle → self-updating → pattern-b.
- Dialogue is ordered exactly as the source (lines 1, 2, 3 in s4; line 4 in s6).
- The retreat preserves relative blocking; no actor passes through the
  terminal or the doorway frame in the rendered composition.
