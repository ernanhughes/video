# 08 — Production Method Selection (router status)

Policy from the amendment, with current implementation state:

| Method | State | Evidence |
| ------ | ----- | -------- |
| Blender structured 3D | AVAILABLE | ANIME-02..06 renders; evaluators |
| Remotion composition | AVAILABLE | R1c decision; untouched this stage |
| FFmpeg media | AVAILABLE | probing/encoding used by every check |
| Structured 2D (billboard) | TESTED, LIMITED | ANIME-05 D-lite; no dialogue/acting proof |
| Generative finishing (C) | NOT AVAILABLE at this budget; QUALIFIED WITH LIMITS previously | ANIME-05 C1/C2 |
| Direct generative video | NOT QUALIFIED (tested class); provider interface ready | ANIME-05 A; providers.py |
| Fast external provider | FUTURE, interface only | replay/simulated/guarded adapters |

Selection rule implemented in practice (not code-routed yet):
state-carrying shots → Blender only; technical/educational → Remotion;
finishing → requires an explicitly available provider and validated base;
unsupported methods return explicit unavailable/deferred/not-qualified.

Non-available methods never block structured production: the revision demo,
search demo, and full check suite ran with zero generative capability.

Not built: a dynamic router service. Unjustified until >1 qualified method is
simultaneously available at the same budget (ANIME-08+).
