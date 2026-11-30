# Protocol amendment A2 (2026-11-29, before Arm A candidates)

Arm A implementation changes: Wan2.1-T2V-1.3B → **AnimateDiff (SD1.5 motion
module, local)**.

Reasons: Wan fits VRAM (11.65 GB) but costs ~550 s fixed + ~4 s/step at 17f
(`08b-throughput.md`), projecting to 40+ min/shot at 20 steps and ~13 h at the
original 30-step budget — incompatible with the retry budget (3/shot), the
variance seed, and any revision loop on this box. Throughput-BLOCKED, not
capability-blocked; the model, prompts, and harness remain valid for a
stronger runner.

AnimateDiff keeps Arm A what the protocol requires: direct generative video
from text + character description, no B renders/skeletons/depth as input,
local, $0. Its known weaknesses (identity drift, 512p native, dated motion
fidelity) are measured, not assumed — they are the comparison findings.
