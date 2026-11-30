# 13 — Known Limitations

1. Checks validate declared intent (framing mode, expected regions, held
   windows). They are QA gates, not taste.
2. Matte-dependent checks (presence/framing) are NOT_EVALUATED without a
   Blender matte pass; generative clips mostly lack this.
3. `object_follows_hand` cannot distinguish "cup held still while hand moves"
   from "both static" beyond the displacement threshold; use explicit held
   windows and review.
4. Cup detection is color-tuned; other props need tailored detectors.
5. Geometric search scores render-worthiness; it cannot rank beauty. Budget
   200 produced more valid alternatives, not a better maximum.
6. VLM judge remains unreliable/uncalibrated and is DEFERRED, not solved.
7. Revisions that need new code (material override, new anchors) are
   implementation work; only manifest-level revisions are demonstrated.
8. No dynamic production router exists yet (deliberate; one qualified method
   is not a routing problem).
9. Figure identity/continuity across shots remains manifest-validated, not
   pixel-verified (ANIME-05 identity proxy was palette-confounded).
10. 05B narrative gaps (sit, speech, doors) unchanged.
