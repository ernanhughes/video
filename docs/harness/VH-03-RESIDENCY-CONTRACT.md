# VH-03 — Residency contract (persistent worker + GPU lease)

## Worker protocol (`tools/vh03/jeveration_worker.py`, client `video_models/resident.py`)

- stdio JSON-lines; one resident process, sequential requests. No HTTP,
  no network, no retained authority (every inference op carries its own
  `authorize: true` plus the env gate, recorded per response).
- Handshake: `{ready, pid, adapter_version, torch, cuda, load_s}`. Library
  chatter is redirected to stderr — stdout carries protocol only. Client
  tolerates a bounded number of pre-handshake non-JSON lines, then fails.
- Request correlation by id with timeout; timeout terminates the whole
  tree. Observed PID mismatch (venv launcher respawn) is handled by
  tracking launcher + worker PIDs and killing both trees — never by
  requiring them to match.
- Shutdown is explicit and verified; failure to shut down escalates to
  terminate + cooldown.

## Lease (`video_harness/leases.py`, `video models leases`)

- One exclusive holder. Acquire is atomic-create; conflicts refuse with the
  holder identity (never preempt, never kill unrelated processes).
- Staleness recovery only: dead owner PID or heartbeat older than 120 s.
- Capacity gate: `check_capacity(min_free_mb)` refuses with an explanation
  when external occupancy exceeds budget.
- Watchdog gap (known): heartbeats are cooperative; a wedged holder with a
  live PID holds the lease until TTL expiry.

## Eviction rule

Unload → verify release (process gone + total GPU within 512 MiB of
pre-run baseline, per-PID accounting unavailable) → next load. A failed
verification blocks the next load behind a cooldown and is recorded, not
retried blindly.
