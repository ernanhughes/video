# VH-09A — Action coverage and object exchange

Source narrative: `productions/unseen-ledger-v1/narrative-v0.2.json`
sha256 `9a7a0438f2d25ac31a834de744ac92b047b7ea879af348516d804d1737b0f819`.
Machine-readable ledger: `vh09a-evidence/requirement-coverage.json`.
Rendered v2 film: `build/vh09a/unseen-ledger-v2.mp4`
sha256 `295bee043025db65fa49c5563815f6c2d7e20f28d7f3275736fce9ebbac33532`.

## 1. Requirement ledger (abridged)

| ID | Requirement | v1 storyboard | v2 staged | Evidence |
|---|---|---|---|---|
| R1 | Two distinct characters | unsupported | demonstrated (2D appearance) | 14 character layers; colour tracks visible |
| R2 | Mira enters/moves | unsupported | demonstrated (2D translation) | Mira centroid 602→746 px mid-shot |
| R3 | Soren enters, keeps distance | unsupported | partial (movement yes, umbrella missing) | Soren 945→890 px; no umbrella layer |
| R4 | Four dialogue lines, correct speaker/text | demonstrated | demonstrated | 4/4 measured SAPI lines and captions |
| R5 | Page released onto bench | unsupported | demonstrated (state + visible 2D) | `m5`: holder None, surface bench; prop x 863→749 px |
| R6 | Wind, catch, almost-smile | unsupported | partial: catch yes; wind/smile no | `m7` holder Soren; `m7b` reaction `approximated_static` |
| R7 | Emotional intent / subtext | unsupported | unsupported as performance | intent strings retained; no facial/body evaluator |
| R8 | Object continuity across shots | unsupported | demonstrated symbolic | WorldState transitions + `check_teleport` |
| R9 | Shot direction / camera | approximated | approximated | template panels + generic zoom only |
| R10 | Complete audiovisual artifact | demonstrated | demonstrated | 21.100 s, 1280×720@30, audio |

`demonstrated` here means the specific named capability was executed and
observed. It never means natural-looking performance.

## 2. Action capability matrix

| Narrative action | Selected capability | Status | Honest qualification |
|---|---|---|---|
| walk | typed directive → Video IR x translation | demonstrated | 2D translation; no articulated gait |
| turn / look | none | approximated | static; diagnostic `approximated_static` |
| reach | small stage offset | approximated | no arm/IK/contact |
| pickup | `WorldState.pickup` + prop layer follows holder | demonstrated | symbolic + 2D attachment |
| release | `WorldState.release` + prop placed on surface | demonstrated | symbolic + 2D placement |
| transfer | `release("handoff")` → `pickup(target)` | demonstrated | symbolic + 2D hand-over; no finger geometry |
| reaction | none | approximated | intent recorded only |
| facial expression | unavailable | unsupported | not claimed |
| object physics / wind | unavailable | unsupported | not claimed |
| articulated rig | Blender puppet exists | NOT_EVALUATED | not integrated in this compiler |

## 3. Object exchange: separate qualification levels

The page exchange is qualified at four distinct levels:

| Level | Result | Evidence |
|---|---|---|
| Symbolic ownership transition | **PASS** | initial holder Soren; `m5` holder None/bench; `m7` holder Soren; manifest `state_after` per action |
| Visible 2D attachment / hand-over | **PASS** | prop colour detected in every shot; centroid moves 901→863→803→749 (release) →807→863 (pickup) |
| Correct 3D geometry / contact | **NOT_EVALUATED** | no rigged hands, IK, collision or `WorldBlock` geometry built |
| Natural-looking performance | **NOT_EVALUATED** | no performance evaluator or human artistic assessment |

The visible hand-over is a 2D sprite attachment. It must not be described as
a rigged physical handover.

## 4. Held-out narrative coverage

`productions/heldout-vh09a/narrative.json` (The Ferry Ticket):

| Requirement | Status | Evidence |
|---|---|---|
| Lena crosses the pier | demonstrated 2D translation | Lena centroid 567→706 px |
| Oskar looks at ticket | approximated static | diagnostic emitted |
| Ticket transferred Lena → Oskar | demonstrated symbolic + visible 2D | holder `lena` → `oskar`; prop x 709→941 px |
| Grip closes (reaction) | approximated static | diagnostic emitted |
| Ticket left on railing | demonstrated symbolic + visible 2D | holder None/surface railing; prop x 941→837 px |
| Three dialogue lines | demonstrated | measured SAPI + captions |
| Wary gratitude performance | unsupported | intent recorded, not performed |

## 5. Diagnostics guarantee

Every typed action produces a manifest record with `status` and `detail`.
Missing capabilities are reported, not silently substituted:

- `turn/look/reaction` → `approximated_static`;
- `reach` → `approximated_2d_offset`;
- invalid pickup (double-hold), transfer without target, unknown actor/object
  and teleport violations raise `CompileError` and stop the build.

## 6. Verdict

- Symbolic action/state compilation: **PASS**.
- Visible 2D action staging: **PARTIAL/PASS within 2D limitations**.
- Complete physical action compilation: **NOT ACHIEVED**.
