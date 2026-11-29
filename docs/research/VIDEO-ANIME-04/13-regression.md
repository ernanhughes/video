# 13 — Regression and Negative Test Results

- Suite: **72 passed** (`pytest -o addopts=""`, ~7 s), zero failures. (51 before ANIME-04.)
- New `tests/test_anime04.py` (21 tests): slerp/mat3_to_quat/FK-exactness, pickup/release/double-hold/release-without-attach/unknown-object/teleport/epsilon/held-exempt/missing-object, duplicate-instance, unknown-ref, version-mismatch, state-unknown-object, NaN transform, missing provenance, attachment rules, STAGED-label enforcement, W1→W2→W3 manifest continuity, 5 rendered-shot cross-checks, IK slide improvement (5× margin), missing-asset Blender failure (fast rc≠0).
- ANIME-02/03 suites green unmodified (sidecar additions are optional fields; `world=None` defaults hold).
