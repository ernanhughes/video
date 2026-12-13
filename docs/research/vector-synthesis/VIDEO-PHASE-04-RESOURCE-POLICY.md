# VIDEO-PHASE-04 — Resource and execution policy

Status: **ACTIVE for Phase 04 planning and workstreams.**

## 1. Verified environment

- Windows 11 Pro 10.0.26300.
- Intel Core i9-12900KF, 16 cores / 24 threads.
- ~128 GiB visible RAM.
- NVIDIA RTX 2060, 12,288 MiB VRAM, driver 610.88.
- Python 3.13.15 in `C:\Projects\video\venv`.
- FFmpeg 9.0.1-full_build.
- Blender 4.5.16 LTS at `.tools/blender-4.5.16-windows-x64/blender.exe`.
- C: ~2.18 TiB free at baseline inspection.

Re-verify before making resource claims. Do not assume a historical route,
model or path is still available.

## 2. Execution classes

### Deterministic local

Allowed without special approval:

- Python/CPU tooling and tests.
- SVG rasterisation and Pillow composition.
- FFmpeg encode/probe/mix.
- Blender rendering within an explicit job.
- SAPI speech generation using installed voices.
- Existing retained assets and productions.

### Authorised model execution

Requires explicit dispatch and a recorded authorisation scope:

- Worker routes at `http://127.0.0.1:7317` when Worker is running.
- Existing local models already installed.
- Free or prepaid routes explicitly authorised for the task.

Every run records:

- actual provider and model identity;
- route and adapter;
- prompt/version and configuration;
- decoding settings where exposed;
- attempt count;
- start/end and wall time;
- output digests;
- exit status and error;
- monetary cost, zero if free;
- resource lease and peak memory where measurable.

A registered model is not a qualified capability. Availability is not
qualification.

### Prohibited without new explicit approval

- New checkpoint or model downloads.
- Paid inference.
- Ollama.
- Retrying wholesale Jeveration complete-frame synthesis under unchanged
  conditions.
- Starting Worker merely because a UI, report or test opened.
- Simultaneously loading models that exceed 12 GB VRAM.
- Training or fine-tuning models.

## 3. Worker policy

Worker is an execution service, not a production dependency.

- Do not start Worker automatically.
- Do not keep Worker running continuously.
- Do not restart it after a timeout unless a task explicitly needs it.
- Record the actual work-request ID and returned model identity.
- A stopped Worker is not a production blocker.
- If a route is unavailable, record the blocker; do not silently substitute a
  different paid model.

The VP-02 director result was retained before the last Worker timeout; no rerun
is required.

## 4. GPU policy

- The RTX 2060 is a single exclusive resource.
- Acquire a lease before loading a model or starting a GPU render.
- Do not co-load models that exceed 12 GB.
- Do not run a Blender GPU render and a model inference job concurrently unless
  the combined budget is explicitly verified.
- Release the lease and record completion/failure.
- CPU-only deterministic rendering does not require a GPU lease.
- External GPU use cannot be fully prevented; note it if observed.

## 5. Budgets and receipts

Each workstream declares before execution:

- maximum model calls;
- maximum attempts per call;
- maximum wall time;
- maximum GPU time;
- maximum paid cost (normally 0);
- storage budget;
- stop conditions.

Receipts are retained even on failure. A failed receipt proves the attempt, not
the capability.

## 6. Data retention

Retain:

- source excerpts and provenance;
- actor/environment/voice assets and versions;
- director raw and resolved responses;
- motion/performance traces;
- initial, pilot and corrected media;
- findings, corrections and protected checks;
- rebuild receipts and comparisons;
- model/run receipts;
- human review stimuli and raw responses.

Do not overwrite an initial candidate. Do not delete failed candidates merely
because they are unattractive. Do not commit large disposable frame caches;
retain the encoded evidence and regenerate frames when required.

## 7. Protected information and held-out data

- Held-out labels are not training or tuning data.
- No implementation agent may read held-out answers.
- VI-01B requires independent custody, access isolation, a separate
  execution/scoring owner and reviewer sign-off before execution.
- Do not change labels to accommodate implementation behaviour.
- Do not expose `blind-map.json` before review responses are recorded.
- Do not use production corrections to infer held-out answers.

## 8. Human review data

- Record observer type separately: owner, independent, unfamiliar.
- Obtain consent to retain responses and media.
- Store raw responses; summarise without altering meaning.
- Do not record identifying information that is not needed.
- Do not present a leading intended emotion before asking what was perceived.
- If no observer is available, record NOT_EVALUATED.

## 9. Reproducibility

Distinguish:

- **BYTE_IDENTICAL** — same bytes.
- **CONTENT_IDENTICAL** — decoded content equivalent under a stated metric.
- **CONTENT_EQUIVALENT** — semantically equivalent with measured differences.
- **UNEXPLAINED** — difference not classified.

Do not call a content-identical rerender byte-identical. Do not weaken
clean-workspace rebuild requirements to make a cache look successful.

## 10. Storage and cleanup

- Keep production evidence under `productions/<id>/`.
- Keep disposable frame caches out of long-term retention.
- Remove generated batch/text caches after a render when not needed as evidence.
- Do not commit model weights or large third-party assets without an explicit
  licensing decision.
- Preserve permanent baseline films and their digests.

## 11. Stop conditions

Stop and report if:

- a model route is unavailable or unaffordable;
- a new download would be required;
- GPU memory would be exceeded;
- held-out isolation is missing;
- a required artifact digest does not match;
- a correction would alter protected information;
- the only way to proceed is an unauthorised paid or generative route.
