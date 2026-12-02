# 04 — Production Knowledge

Five entries seeded from ANIME-04..06 evidence, each with claim, evidence,
tags, confidence, stage:

- K-CAM-001 accepted full-body camera (camera/full_body/cafe) — evidence is
  the literal config JSON; **used by the guided search**.
- K-CAM-002 close-ups declared partial (framing rule).
- K-STEP-001 interactions need staged reach + attach/release.
- K-LIGHT-001 day/dusk lighting values.
- K-PROP-001 book grasp point.

Access: `knowledge_for(*tags)`; recipe templates may reference
`knowledge:<tag>` for defaults (the machinery is tested via K-CAM-001).

Status: initial capability, not a knowledge base. Retrieval is tag filters
over a small list; no ranking, no learning, no contradictions handling.
Promotion path (ANIME-08): when two entries conflict, keep both with stage
and evidence, and let evaluation decide per production.
