# VH-03 — Proposal: multi-model execution on a 12 GB budget

## Problem (measured in VH-02)

One Jeveration cold load holds ~11.9 GB total GPU. The machine cannot host
two large models at once. Every image currently pays a 60–675 s reload.
VH-03 must make many-model production practical on this hardware — through
scheduling and residency, not bigger hardware.

## Scope (no generic task graph, no Theta, no new services)

1. **Residency manager**: explicit load/unload around single-model
   residency; verified GPU release between residents (reuse the VH-02
   cleanup rule); a load ledger (what, when, peak, release).
2. **Persistent Jeveration process experiment**: keep the pipeline resident
   across a candidate batch; measure per-image marginal cost vs cold load.
   Adopt only on measured win; keep the subprocess path as fallback.
3. **Second resident**: qualify one complementary specialist end-to-end
   through the same adapter pattern (candidates: Wan2.1-T2V-1.3B for
   video, Qwen2.5-VL for vision evaluation — both present locally).
   Two qualified residents cooperating (generate → evaluate) is the
   acceptance bar, not two co-resident models.
4. **Provider routing**: capability → adapter selection honoring budget
   (max_wall_s, VRAM headroom) with explicit refusal when unsatisfiable.
5. **Cost calculator**: film-level arithmetic from measured numbers
   (inferences × wall + loads + render), feeding the production dashboard.

## Acceptance sketch

Two specialist models cooperate in one production (e.g. Jeveration frame +
video-model or VLM judgment) with receipts; eviction between residents
verified; no OOM across a scripted sequence; calculator predicts a
benchmark run within 25% before it executes.
