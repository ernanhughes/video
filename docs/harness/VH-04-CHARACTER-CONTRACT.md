# VH-04 — Character contract (inventory + new record)

## WP-A inventory: what exists and what is reused

**Reused directly (no new code):**

- `AssetEntry` / `Catalogue` / `load_catalogue` / `get` / `verify`
  (`library.py`) — the production `characters/catalogue.json` is a new
  DATA file on the proven implementation. AssetKind.CHARACTER already
  existed; no enum change was needed.
- Arena provenance (`arena/*.json`: candidate, digest, run, human decision
  with rationale) — character registration verifies against it rather than
  re-stating it.
- `GenerationRequest.fingerprint`, receipt digests, `GuardedProvider` —
  candidate identity and authorization flow unchanged.
- `WorldState.check_teleport` semantics — referenced for object continuity;
  character identity is a separate, weaker claim (see below).

**Deliberately NOT reused (different production line):**

- `CharacterRef` / `ShotManifest` / recipe `materialize()` belong to the
  Blender/ANIME shot line (character "aria", skeletons, motions). Forcing
  the harness's 2D portrait references into rigged-character contracts
  would be speculative coupling. A future bridge maps appearance versions
  to CharacterRefs when that line engages; until then the two lines share
  only the catalogue mechanism and the digest discipline.

**Genuinely new (`video_harness/characters.py`, ~120 lines):**

- `CharacterRecord`: narrative identity → appearance versions → reference
  assets (digest-bound) + optional geometry/rig/motion/voice slots (all
  explicit None until filled) + provenance + qualification.
- No second asset library: one record, one production catalogue entry,
  one source PNG. Two shots referencing CHAR-001 resolve to the same
  digest — proven by test, not asserted.

## Identity layers (kept distinct on purpose)

1. Narrative identity — who the character is (description, source).
2. Visual identity — versioned appearance constraints + references.
3. Appearance version — constraints + assets may evolve; narrative does not.
4. Production state — costume/scene-specific, per-shot, never stored on the record.
5. Generated depiction — a run output that may or may not depict the character.
6. Evaluation evidence — measurements about depictions, not the character.

A shared character ID across shots proves shared INTENT (reference
continuity, checkable by digest). Whether pixels depict the same person is
visual identity, measured separately and never inferred from the ID.

## Qualification stance

`unqualified` at registration. Human acceptance of a depiction is preserved
verbatim as provenance; it is not broadened into identity qualification.
Per-dimension identity verdicts (WP-E) accumulate as evidence; no
threshold in this package promotes a depiction to an identity proof.
