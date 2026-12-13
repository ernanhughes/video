"""VH-09A: bounded director-proposal contract and validator.

No authorized reasoning model is available in this environment (registry:
Jeveration image model + Qwen-VL observer only). This module defines the
structured seam a future director model would use, and validates proposals
against source beats and the *available* production capabilities. It does
not generate direction and makes no intelligence claim.

Only proposals validated here could be handed to the compiler; unsupported
cameras/motions are rejected rather than silently ignored.
"""

from __future__ import annotations

from pydantic import BaseModel, Field

from video_harness.compiler import NarrativeExport

DIRECTOR_VERSION = "0.1"
SUPPORTED_CAMERAS = {"static", "push_in"}
SUPPORTED_MOTIONS = {"none", "walk", "reach", "turn", "look", "reaction",
                     "step_back", "step_lateral", "set_view"}
SUPPORTED_VIEWS = {"front", "three-quarter", "rear-three-quarter", "rear"}


class DirectorProposal(BaseModel):
    version: str = DIRECTOR_VERSION
    shot_groups: list[list[str]] = Field(min_length=1)
    camera_by_beat: dict[str, str] = Field(default_factory=dict)
    motion_by_beat: dict[str, str] = Field(default_factory=dict)
    view_by_beat: dict[str, str] = Field(default_factory=dict)
    pauses_s: dict[str, float] = Field(default_factory=dict)
    reaction_beat_ids: list[str] = Field(default_factory=list)
    rationale: str = ""


class DirectorDiagnostic(BaseModel):
    severity: str  # error | warning
    code: str
    detail: str


class DirectorValidation(BaseModel):
    accepted: bool
    coverage: float
    diagnostics: list[DirectorDiagnostic] = Field(default_factory=list)
    beat_to_group: dict[str, int] = Field(default_factory=dict)


def validate_director_proposal(narrative: NarrativeExport,
                               proposal: DirectorProposal) -> DirectorValidation:
    diagnostics: list[DirectorDiagnostic] = []
    beats = {beat.id: beat for scene in narrative.scenes for beat in scene.beats}

    if proposal.version != DIRECTOR_VERSION:
        diagnostics.append(DirectorDiagnostic(
            severity="error", code="unsupported_version",
            detail=f"proposal version {proposal.version!r} != {DIRECTOR_VERSION!r}"))

    beat_to_group: dict[str, int] = {}
    for group_index, group in enumerate(proposal.shot_groups):
        if not group:
            diagnostics.append(DirectorDiagnostic(
                severity="error", code="empty_shot_group",
                detail=f"shot group {group_index} is empty"))
        for beat_id in group:
            if beat_id not in beats:
                diagnostics.append(DirectorDiagnostic(
                    severity="error", code="unknown_beat",
                    detail=f"shot group references unknown beat {beat_id!r}"))
                continue
            if beat_id in beat_to_group:
                diagnostics.append(DirectorDiagnostic(
                    severity="error", code="duplicate_beat",
                    detail=f"beat {beat_id!r} appears in groups "
                           f"{beat_to_group[beat_id]} and {group_index}"))
            else:
                beat_to_group[beat_id] = group_index

    missing = sorted(set(beats) - set(beat_to_group))
    for beat_id in missing:
        diagnostics.append(DirectorDiagnostic(
            severity="error", code="missing_beat",
            detail=f"beat {beat_id!r} is not covered by any shot group"))

    for beat_id, camera in proposal.camera_by_beat.items():
        if beat_id not in beats:
            diagnostics.append(DirectorDiagnostic(
                severity="error", code="unknown_camera_beat",
                detail=f"camera assigned to unknown beat {beat_id!r}"))
        if camera not in SUPPORTED_CAMERAS:
            diagnostics.append(DirectorDiagnostic(
                severity="error", code="unsupported_camera",
                detail=f"camera {camera!r} unavailable; supported: "
                       f"{sorted(SUPPORTED_CAMERAS)}"))

    for beat_id, motion in proposal.motion_by_beat.items():
        if beat_id not in beats:
            diagnostics.append(DirectorDiagnostic(
                severity="error", code="unknown_motion_beat",
                detail=f"motion assigned to unknown beat {beat_id!r}"))
            continue
        if motion not in SUPPORTED_MOTIONS:
            diagnostics.append(DirectorDiagnostic(
                severity="error", code="unsupported_motion",
                detail=f"motion {motion!r} unavailable; supported: "
                       f"{sorted(SUPPORTED_MOTIONS)}"))
        if motion != "none" and beats[beat_id].action is None:
            diagnostics.append(DirectorDiagnostic(
                severity="warning", code="motion_without_source_action",
                detail=f"beat {beat_id!r} proposes {motion!r} but the source "
                       "beat carries no typed action; nothing would execute"))

    for beat_id, view in proposal.view_by_beat.items():
        if beat_id not in beats:
            diagnostics.append(DirectorDiagnostic(
                severity="error", code="unknown_view_beat",
                detail=f"view assigned to unknown beat {beat_id!r}"))
            continue
        if view not in SUPPORTED_VIEWS:
            diagnostics.append(DirectorDiagnostic(
                severity="error", code="unsupported_view",
                detail=f"view {view!r} unavailable; supported: "
                       f"{sorted(SUPPORTED_VIEWS)}"))
        if proposal.motion_by_beat.get(beat_id) != "set_view":
            diagnostics.append(DirectorDiagnostic(
                severity="error", code="view_without_set_view",
                detail=f"view {view!r} on {beat_id!r} requires "
                       "motion_by_beat='set_view'"))

    for beat_id, pause in proposal.pauses_s.items():
        if beat_id not in beats:
            diagnostics.append(DirectorDiagnostic(
                severity="error", code="unknown_pause_beat",
                detail=f"pause assigned to unknown beat {beat_id!r}"))
        if pause < 0 or pause > 5.0:
            diagnostics.append(DirectorDiagnostic(
                severity="error", code="invalid_pause",
                detail=f"pause {pause} for {beat_id!r} outside [0, 5]s"))

    for beat_id in proposal.reaction_beat_ids:
        if beat_id not in beats:
            diagnostics.append(DirectorDiagnostic(
                severity="error", code="unknown_reaction_beat",
                detail=f"reaction references unknown beat {beat_id!r}"))

    accepted = not any(d.severity == "error" for d in diagnostics)
    coverage = (len(beat_to_group) / len(beats)) if beats else 0.0
    return DirectorValidation(accepted=accepted, coverage=round(coverage, 4),
                              diagnostics=diagnostics,
                              beat_to_group=beat_to_group)
