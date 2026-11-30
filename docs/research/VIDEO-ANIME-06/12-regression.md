# 12 — Regression Results

- Entry: 74 passed.
- After ANIME-06: **88 passed** (`pytest -o addopts=""`, ~35 s), zero failures.
  - +7 `tests/test_providers.py`: validation, fingerprint, replay
    roundtrip/missing/malformed, simulated labeling, default refusal,
    timeout, replay-without-authorization.
  - +7 `tests/test_anime06.py`: presence/framing modes, lighting jump,
    object visibility/placement/follow, unrelated preservation, state
    continuity, media probe, revision-manifest preservation.
- ANIME-02..05 tests untouched and green; shared assets byte-identical
  (aria anim `9aaa94f2…`, rest `dde2d95f…`, Kenney desk `0164fe82…`).
- No generative inference was run at any point in this stage.
