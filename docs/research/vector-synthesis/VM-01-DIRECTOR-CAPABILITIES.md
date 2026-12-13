# VM-01 — Director capabilities

## 1. Action contract

`ActionDirective` now supports:

- `step_back` - signed backward contact-constrained step with facing unchanged;
- `restage_cut` - cut-based repositioning to a new stage coordinate;
- `set_view` - select a qualified actor view.

`step_lateral` remains a recognized schema value for compatibility, but it is
**not** a supported executable motion. The compiler records it as
`unsupported_approximation` and directs the caller to `restage_cut`. A `view`
field was added. Existing action kinds remain unchanged.

`DirectorProposal` now accepts `view_by_beat` and validates views against the
generic set `front`, `three-quarter`, `rear-three-quarter`, `rear`. A view must
be paired with `motion_by_beat = "set_view"`.

## 2. Qualified capabilities

| Capability | Status | Evidence |
|---|---|---|
| `set_view` Julia rear | qualified | `clips/corridor-ots.mp4` |
| `set_view` Volker front | qualified | `clips/corridor-ots.mp4` |
| `step_back` | qualified | `clips/awakening-retreat-revised.mp4` |
| `restage_cut` | qualified editing operation | `clips/corridor-restaged-s8.mp4` |
| `step_lateral` | **unsupported** | no hip-abduction channel; use `restage_cut` |
| over-the-shoulder composition | qualified | `clips/corridor-ots.mp4` |

## 3. Rejected instructions

The capability manifest rejects:

- `set_view` with an unqualified view (`profile`);
- `set_view` rear on Maya, who has no rear view;
- `step_lateral` as a physical movement (use `restage_cut` for a cut-based
  repositioning);
- true lateral hip abduction;
- `reverse_walk` (use `step_back`).

## 4. Evidence

`productions/vm-01/director-capabilities.json` contains:

- available views per actor;
- valid instructions and their resolution;
- invalid instructions and rejection reasons;
- a director proposal with `view_by_beat` that validates.

## 5. Limits

- The generic director validator knows the view names, not every actor-specific
  view set; actor-specific rejection lives in the VM-01 resolver manifest.
- `step_lateral` is not an executable capability; `restage_cut` is the
  qualified editing operation.
- `set_view` selects a discrete 2D view; it is not continuous rotation.
- Unsupported instructions are rejected, not silently converted.
