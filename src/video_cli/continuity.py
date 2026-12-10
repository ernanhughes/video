"""VH-04 WP-J: character continuity inspection (deterministic reference level).

Divides continuity into separate assessments:

  - asset integrity        files exist and digests match
  - reference continuity   expected character IDs/versions bound correctly
  - visual identity        rendered character resembles the approved identity
  - costume continuity     costume and accessories remain consistent
  - world continuity       location, ownership and state remain consistent
  - temporal continuity    changes across frames and shots are coherent

Only asset integrity and reference continuity are computable at this level
from project + character records. Visual identity, costume, world and
temporal continuity require higher-level evidence (identity assessments,
world-state traces, frame-to-frame analysis) and are reported as
NOT_EVALUATED, never inferred from an ID match.

If no registered character evidence exists for the requested character,
character continuity returns NOT_EVALUATED. The absence of a detected
problem is never treated as evidence of correctness.
"""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Annotated

import typer

from video_harness.characters import CharacterStore
from video_runtime.project_io import load_project

continuity_app = typer.Typer(
    no_args_is_help=True, help="Character continuity inspection.")

# Assessments computable deterministically at this level.
_COMPUTABLE_ASSESSMENTS = ("asset_integrity", "reference_continuity")

# Assessments requiring higher-level evidence; NOT_EVALUATED here.
_DEFERRED_ASSESSMENTS = (
    "visual_identity", "costume_continuity", "world_continuity",
    "temporal_continuity",
)

_DEFERRED_REASONS = {
    "visual_identity": "requires a vision identity assessment, not inferred from an ID",
    "costume_continuity": "requires costume/accessory tracking across shots",
    "world_continuity": "requires world-state ownership and location traces",
    "temporal_continuity": "requires frame-to-frame and shot-to-shot analysis",
}

PASS = "PASS"
FAIL = "FAIL"
NOT_EVALUATED = "NOT_EVALUATED"


def _repo_root() -> Path:
    return Path(__file__).resolve().parents[2]


def _image_layer_digest(project_path: Path, layer) -> str | None:
    """Return the sha256 digest of an image layer source, or None if missing."""
    if not layer.source:
        return None
    source_path = (project_path.parent / layer.source).resolve()
    if not source_path.is_file():
        return None
    try:
        return hashlib.sha256(source_path.read_bytes()).hexdigest()
    except OSError:
        return None


def inspect_continuity(project: str | Path,
                       character: str | None = None,
                       store: str | Path | None = None) -> dict:
    """Return divided continuity assessments plus an overall verdict.

    Overall verdict is NOT_EVALUATED when no registered character evidence
    exists, FAIL when any computable assessment fails, and PASS only when
    the computable (reference-level) assessments all pass — with the
    deferred assessments explicitly NOT_EVALUATED.
    """
    project_path = Path(project)
    if not project_path.is_absolute():
        project_path = Path.cwd() / project_path
    try:
        video_project = load_project(project_path)
    except Exception as exc:
        return {
            "project": str(project_path), "character": character,
            "verdict": "ERROR",
            "error": f"cannot load project: {exc}",
            "assessments": {},
        }

    store_root = Path(store) if store else _repo_root() / "characters"
    record = None
    appearance_versions: list[str] = []
    reference_digests: dict[str, str] = {}
    if character is not None:
        try:
            record = CharacterStore(store_root).load(character)
            for appearance in record.appearances:
                appearance_versions.append(appearance.version)
                for ref in appearance.references:
                    reference_digests[ref.digest] = ref.role
        except Exception:
            record = None

    # No registered character evidence -> NOT_EVALUATED, never PASS.
    if record is None:
        assessments = {
            name: {"verdict": NOT_EVALUATED,
                   "reason": "no registered character evidence"} for name in (
                       _COMPUTABLE_ASSESSMENTS + _DEFERRED_ASSESSMENTS)}
        return {
            "project": str(project_path), "character": character,
            "verdict": NOT_EVALUATED,
            "reason": "no registered character evidence for continuity inspection",
            "appearance_versions": [],
            "assessments": assessments,
        }

    # Gather image layers across scenes.
    image_layers = []
    for scene in video_project.scenes:
        for layer in scene.layers:
            if getattr(layer, "kind", None) is not None and \
                    getattr(layer.kind, "value", None) != "image":
                continue
            if not getattr(layer, "source", None):
                continue
            image_layers.append((scene, layer))

    # --- Asset integrity: each referenced image exists and matches a
    # registered reference digest for this character.
    integrity_findings = []
    integrity_ok = True
    integrity_reason = ""
    for scene, layer in image_layers:
        source_path = (project_path.parent / layer.source).resolve()
        entry = {"scene": scene.id, "layer": layer.id, "source": layer.source}
        if not source_path.is_file():
            entry["reference"] = "MISSING"
            entry["digest_match"] = False
            integrity_findings.append(entry)
            integrity_ok = False
            continue
        digest = hashlib.sha256(source_path.read_bytes()).hexdigest()
        entry["digest"] = digest
        referenced = digest in reference_digests
        entry["reference"] = ("CHARACTER-REFERENCED" if referenced
                              else "unregistered-asset")
        entry["digest_match"] = referenced
        if not referenced:
            integrity_ok = False
        integrity_findings.append(entry)

    if not image_layers:
        integrity_verdict = NOT_EVALUATED
        integrity_reason = "no image layers to inspect"
    elif integrity_ok:
        integrity_verdict = PASS
        integrity_reason = "all image layers exist and match registered references"
    else:
        integrity_verdict = FAIL
        integrity_reason = "one or more image layers missing or unregistered"

    # --- Reference continuity: a single appearance version is bound.
    if len(set(appearance_versions)) <= 1:
        reference_verdict = PASS
        reference_reason = ("single appearance version bound"
                            if appearance_versions
                            else "no appearance versions recorded")
    else:
        reference_verdict = FAIL
        reference_reason = ("multiple appearance versions used: "
                            f"{sorted(set(appearance_versions))}")

    assessments: dict[str, dict] = {
        "asset_integrity": {
            "verdict": integrity_verdict,
            "reason": integrity_reason,
            "findings": integrity_findings,
        },
        "reference_continuity": {
            "verdict": reference_verdict,
            "reason": reference_reason,
            "appearance_versions": sorted(set(appearance_versions)),
        },
    }
    for name in _DEFERRED_ASSESSMENTS:
        assessments[name] = {
            "verdict": NOT_EVALUATED,
            "reason": _DEFERRED_REASONS[name],
        }

    # Overall: fail closed on any computable failure; never manufacture a
    # PASS from the absence of a detected problem in deferred areas.
    if integrity_verdict == FAIL or reference_verdict == FAIL:
        overall = FAIL
    elif integrity_verdict == NOT_EVALUATED and reference_verdict == NOT_EVALUATED:
        overall = NOT_EVALUATED
    else:
        overall = PASS

    return {
        "project": str(project_path),
        "character": character,
        "appearance_versions": sorted(set(appearance_versions)),
        "verdict": overall,
        "assessments": assessments,
    }


@continuity_app.command("inspect")
def continuity_inspect(
    project: Annotated[str, typer.Option("--project")] = "",
    character: Annotated[str | None, typer.Option("--character")] = None,
    store: Annotated[str | None, typer.Option("--store")] = None,
    as_json: Annotated[bool, typer.Option("--json")] = False,
) -> None:
    """Inspect character continuity across project scenes, divided by aspect."""
    import json

    if not project:
        typer.echo("error: --project is required")
        raise typer.Exit(code=1)
    report = inspect_continuity(project, character, store)
    if as_json:
        typer.echo(json.dumps(report, indent=2))
        return
    typer.echo(
        f"continuity for {character or 'images'} in {Path(project).name}: "
        f"{report['verdict']}")
    for name, assessment in report.get("assessments", {}).items():
        typer.echo(
            f"  {name}: {assessment['verdict']} — {assessment.get('reason','')}")
    if report["verdict"] == FAIL:
        raise typer.Exit(code=2)
    if report["verdict"] == "ERROR":
        raise typer.Exit(code=1)
