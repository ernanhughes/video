# 05B — Stretch Benchmark Gap Assessment (no new implementation)

Original ANIME-01 narrative vs demonstrated capability (all arms):

| Beat | B (structured) | A (direct T2V) | C (hybrid) | D (billboard) |
| ---- | -------------- | -------------- | ---------- | ------------- |
| Enter cafe / walk | ✅ W1 | prompt-dependent | ✅ via B base | ✅ flat walk |
| Sit on chair | ❌ no sit motion/anchor use | maybe (uncontrolled) | ❌ inherits B gap | ❌ |
| Pick up cup | ✅ staged reach+attach | prompt-dependent | ✅ via B base | ❌ no props |
| Look out window | ❌ no gaze/head acting | maybe | ❌ inherits B gap | ❌ |
| Speak one line | ❌ no voice/lip-sync | maybe (no audio eval) | ❌ inherits B gap | ❌ |
| Multi-shot continuity | ✅ validated | unproven | ✅ if C preserves | partial |

05B verdict (to be finalized after A/C outputs): the structured path cannot
honestly claim the full narrative today; gaps are explicit, not worked around
with cuts. A/C may render sitting/speaking-like pixels without controllable,
continuous state — that asymmetry (pixels vs state) is itself a finding for
the router thesis (§8 of the authorization).
