# 12 — Limitations

1. **One scene family, one rater.** Reuse evidence is a two-shot café scene
   authored by the same agent; no independent human timing was measured.
2. **Literal-count proxy.** Authored-literal counting approximates effort; it
   can be gamed and does not capture design thought.
3. **Embedded world duplication.** Environment entries carry full world
   blocks; B manifests are larger than A even with less authored effort.
4. **Planner is keyword-based.** No prose understanding, no narrative
   reasoning; that remains the external planner's job.
5. **Knowledge store is tiny and unranked.** Five entries; conflicts and
   decay are unhandled.
6. **Search knowledge only helps within its trained range.** K-CAM-001 is for
   café full-body; applying it to other framings could be a false prior.
7. **Versioning is additive only.** No migration, no appearance-regression
   checks across versions.
8. **Asset catalogue is local JSON.** Not a production database; concurrency
   and multi-user editing are out of scope.
9. **Cup v2 demo is visual only.** No automatic check ties version changes to
   downstream acceptance.
10. **Generative provider remains unavailable by policy**, so no A/B involving
    generated media was attempted here.
