# VE-00 — Narrative Export Contract v1 (versioned, read-only)

Purpose: the ONLY integration surface between Writer (literary canon, authoritative) and Video (cinematic production). No direct cross-repo imports. No Video writes to canon. Fields below use HAVE (exists in a Writer DTO/store today) / NEED (must be added; do not fabricate).

## Envelope

```json
{
  "contract_version": "narrative_export/v1",
  "exported_at": "RFC3339",
  "source": {
    "manuscript_id": "NEED (stable project-level id; today: project path + project.id from narrative loader)",
    "book_id": "HAVE (manuscript_ir ManuscriptChapterIRDTO.book_id; narrative project.id)",
    "chapter_ids": "HAVE (chapter DTO ids; manuscript_ir chapter_id)",
    "revision": "HAVE-ish (manuscript_ir source_hash + schema_version writer_manuscript_ir.v1 + snapshots; story_state ledger revisions) — NEED single revision pointer",
    "digest": "NEED (canonical hash over included units; today: per-unit content_hash/source_hash only)"
  },
  "scenes": [ { "scene_export": "see below" } ]
}
```

## Scene export unit

```json
{
  "scene_id": "HAVE (scene defs, aggregates, film scenes, story_state queries) — NEED single canonical scene key across literary/cinematic stores",
  "purpose": "NEED (scene-level purpose is not first-class; nearest: SDD bands, intent records, analysis intent fields)",
  "characters": "HAVE ids/names/roles (translation payload characters[] with character_key/name/scene_role; story_state entities; KG nodes) — NEED canonical descriptions (book/codex) + per-scene role/goals",
  "character_descriptions": "NEED (canon descriptions live in book/codex; not joined to scenes today)",
  "dialogue": "NEED (utterance-level attribution; today: embedded in chapter/scene text + manuscript_ir sentences, unattributed)",
  "objectives": "NEED (nearest: intent DTOs, goal streams, episode suggested views — none scene-keyed)",
  "emotional_context": "NEED (nearest: tone/mood strings in translation payload film_scene.tone, analysis metrics avg_tension)",
  "locations": "HAVE (aggregate locations[] with name/location_type/is_primary; translation primary-location logic) — NEED canonical descriptions + spatial anchors for WorldBlock",
  "objects": "NEED as scene-scoped props (nearest: story_state OBJECT entities, blender props presets, WorldBlock instances — unjoined)",
  "relationships": "HAVE (narrative relationships, story_state threads, KG edges) — NEED scene-scoped slice",
  "ordered_events": "NEED (nearest: narrative events, scene_graph planned events, beats[] — NEED single ordered event list with ids)",
  "initial_state": "NEED (nearest: story_state book-state projections, WorldState objects dict — NEED scene convention)",
  "final_state": "NEED (same as initial; NEED delta convention)",
  "continuity_requirements": "NEED (nearest: SDD continuity bands, metadata constraints, WorldState.check_teleport rules — NEED explicit per-scene list)",
  "provenance": "HAVE-ish (manuscript_ir spans/hashes/snapshots; KG provenance dicts; lineage trace DTOs) — NEED uniform {source_path, span, hash, revision, producer} per field"
}
```

## Source mapping (where each HAVE comes from)

| Field | Primary source | Secondary |
|---|---|---|
| manuscript/chapter/book ids, spans, hashes | `manuscript_ir` (`ManuscriptChapterIRDTO`, snapshots) | `compiler` IR, `narrative` loader/parser |
| entities/relationships/threads/canon status | `story_state` facade/queries (`CanonStatus`, thread query MD) | `knowledge_graph` (nodes/edges/ontology), `narrative` graph |
| scene structure (characters/locations/beats/overlays/validation) | `SceneDefinitionAggregate` (`models.py:40-47`) | translation payload (`film_scene/characters/locations`) |
| chapter checks/constraints/beats | `metadata` compiled packs/contracts | `sdd` bands, `intent` records |
| wiki context | `wiki.select_context` (chapter-keyed) | — (scene-keying is NEED) |
| dialogue/objectives/emotion/purpose/state deltas | — | NEED (new extraction work, VE-02..VE-03) |

## Rules
1. Additive only: v1 readers ignore unknown fields; new fields require contract minor bump + fixture.
2. Stable ids: scene/character/location/object ids are strings, never reused across renames; renames emit explicit alias records (NEED).
3. Provenance mandatory per scene: at minimum `{manuscript_id, book_id, chapter_ids, revision, digest, exporter_version}`; per-field provenance recommended.
4. No model inference in the exporter: deterministic projection from stored DTOs/snapshots only (keeps Worker-execution law intact; any AI enrichment happens upstream in Writer and is consumed as data).
5. Verification: export fixtures (3+ books incl. multi-chapter + dialogue-heavy + location-heavy) round-trip through Video planning to ShotManifests; hash-pinned.

## Staged fill (maps to roadmap)
- v1.0 (VE-02): envelope + ids/revision + characters/locations/relationships + provenance (all HAVE).
- v1.1 (VE-03): ordered_events + initial/final state + continuity_requirements (needs new deterministic projection over beats + story_state + SDD).
- v1.2 (VE-04): purpose/objectives/emotional_context/dialogue attribution + canonical descriptions join.
