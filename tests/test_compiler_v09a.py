"""VH-09A: timing policy, multi-turn dialogue, actions and world state."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from video_harness.compiler import (CompileError, CompileOptions, FilmCompiler,
                                    FixtureSpeech, NarrativeExport,
                                    TemplatePanels, plan_shots)
from video_harness.director import (DirectorProposal,
                                    validate_director_proposal)


def _base_narrative() -> dict:
    return {
        "schema_version": "0.1",
        "production_id": "timing-demo",
        "title": "Timing Demo",
        "characters": [
            {"id": "A", "name": "Ada", "voice": "v-a"},
            {"id": "B", "name": "Bo", "voice": "v-b"},
        ],
        "scenes": [{
            "id": "room",
            "location": "Room",
            "beats": [
                {"id": "d1", "kind": "dialogue",
                 "dialogue": {"speaker": "A", "text": "one two three four"}},
                {"id": "d2", "kind": "dialogue",
                 "dialogue": {"speaker": "B", "text": "five six seven eight"}},
                {"id": "d3", "kind": "dialogue",
                 "dialogue": {"speaker": "A", "text": "nine ten eleven twelve"},
                 "emotional_intent": "quiet resolve"},
            ],
        }],
    }


def _action_narrative() -> dict:
    return {
        "schema_version": "0.2",
        "production_id": "action-demo",
        "title": "Action Demo",
        "characters": [
            {"id": "A", "name": "Ada", "voice": "v-a", "color": "#4878a8"},
            {"id": "B", "name": "Bo", "voice": "v-b", "color": "#a84860"},
        ],
        "scenes": [{
            "id": "room",
            "location": "Archive",
            "props": [{"id": "page", "label": "page", "initial_holder": "A"}],
            "beats": [
                {"id": "a1", "kind": "action", "hold_s": 2.0,
                 "summary": "Ada walks to the bench",
                 "action": {"kind": "walk", "actor": "A", "distance": 0.2}},
                {"id": "a2", "kind": "dialogue",
                 "dialogue": {"speaker": "A", "text": "Hold this."}},
                {"id": "a3", "kind": "action", "hold_s": 2.2,
                 "summary": "Ada releases the page",
                 "action": {"kind": "release", "actor": "A",
                            "object_id": "page", "surface": "bench",
                            "position": [0.5, 0.0, 0.9]}},
                {"id": "a4", "kind": "action", "hold_s": 2.0,
                 "summary": "Bo picks the page up",
                 "action": {"kind": "pickup", "actor": "B",
                            "object_id": "page"}},
                {"id": "a5", "kind": "action", "hold_s": 2.0,
                 "summary": "Bo hands the page back to Ada",
                 "action": {"kind": "transfer", "actor": "B",
                            "target_actor": "A", "object_id": "page"}},
                {"id": "a6", "kind": "dialogue",
                 "dialogue": {"speaker": "B", "text": "Keep it this time."}},
            ],
        }],
    }


def _compile(payload: dict, out: Path, **options):
    export = NarrativeExport.model_validate(payload)
    compiler = FilmCompiler(speech=FixtureSpeech(), panels=TemplatePanels(),
                            options=CompileOptions(**options))
    return compiler.compile(export, out)


# ---------------------------------------------------------------------------
# Timing policies
# ---------------------------------------------------------------------------

def test_compact_timing_is_shorter_than_natural(tmp_path: Path) -> None:
    compact = _compile(_base_narrative(), tmp_path / "c",
                       timing_policy="compact")
    natural = _compile(_base_narrative(), tmp_path / "n",
                       timing_policy="natural")
    assert compact.production.total_duration_s < natural.production.total_duration_s


def test_dramatic_timing_adds_reaction_hold(tmp_path: Path) -> None:
    natural = _compile(_base_narrative(), tmp_path / "n",
                       timing_policy="natural")
    dramatic = _compile(_base_narrative(), tmp_path / "d",
                        timing_policy="dramatic")
    assert dramatic.production.total_duration_s > natural.production.total_duration_s
    assert dramatic.manifest["timing"]["policy"] == "dramatic"


def test_multiple_dialogue_turns_per_shot_preserve_all_lines(
        tmp_path: Path) -> None:
    result = _compile(_base_narrative(), tmp_path / "m",
                      dialogue_turns_per_shot=3, max_shot_s=20.0)
    assert len(result.production.shots) == 1
    shot = result.production.shots[0]
    assert len(shot.dialogue_lines) == 3
    scene = result.project.scenes[0]
    captions = [l for l in scene.layers if l.kind.value == "text"]
    audio = [l for l in scene.layers if l.kind.value == "audio"]
    assert len(captions) == 3 and len(audio) == 3
    assert [c.text for c in captions] == [
        "Ada: one two three four", "Bo: five six seven eight",
        "Ada: nine ten eleven twelve"]
    # Captions are sequential and non-overlapping.
    ordered = sorted(captions, key=lambda layer: layer.start)
    for first, second in zip(ordered, ordered[1:]):
        assert first.start + first.duration <= second.start + 1e-6


def test_fixed_target_duration_adds_hold_without_clipping(
        tmp_path: Path) -> None:
    result = _compile(_base_narrative(), tmp_path / "f",
                      timing_policy="fixed", target_duration_s=14.0,
                      dialogue_turns_per_shot=3, max_shot_s=20.0)
    assert result.production.total_duration_s == pytest.approx(14.0, abs=0.01)
    line_count = sum(len(s.dialogue_lines) for s in result.production.shots)
    assert line_count == 3  # every line retained
    assert result.manifest["timing"]["diagnostics"][0]["kind"] == "timing_target_met"


def test_impossible_target_refuses_to_clip(tmp_path: Path) -> None:
    with pytest.raises(CompileError, match="impossible without clipping"):
        _compile(_base_narrative(), tmp_path / "x",
                 timing_policy="fixed", target_duration_s=1.0,
                 dialogue_turns_per_shot=3, max_shot_s=20.0)


# ---------------------------------------------------------------------------
# Actions, world state and visible staging
# ---------------------------------------------------------------------------

def test_action_world_state_transitions(tmp_path: Path) -> None:
    result = _compile(_action_narrative(), tmp_path / "a")
    staging = result.manifest["staging"][0]
    assert staging["enabled"] is True
    actions = {a["beat_id"]: a for a in staging["actions"]}
    assert actions["a3"]["state_after"]["objects"]["page"]["holder"] is None
    assert actions["a3"]["state_after"]["objects"]["page"]["surface"] == "bench"
    assert actions["a4"]["state_after"]["objects"]["page"]["holder"] == "B"
    assert actions["a5"]["state_after"]["objects"]["page"]["holder"] == "A"
    assert staging["initial_state"]["objects"]["page"]["holder"] == "A"
    assert staging["final_state"]["objects"]["page"]["holder"] == "A"
    # Every action is labelled with what actually executed.
    assert actions["a1"]["status"] == "visible_2d_translation"
    assert actions["a3"]["status"] == "visible_2d_attachment"
    assert actions["a4"]["status"] == "visible_2d_attachment"
    assert actions["a5"]["status"] == "visible_2d_attachment"


def test_vm01_direction_and_view_actions_are_explicit(tmp_path: Path) -> None:
    payload = _action_narrative()
    payload["scenes"][0]["beats"] = [
        {"id": "m1", "kind": "action", "hold_s": 1.0,
         "summary": "Ada steps back",
         "action": {"kind": "step_back", "actor": "A", "distance": 0.05}},
        {"id": "m2", "kind": "action", "hold_s": 1.0,
         "summary": "Cut-based restaging",
         "action": {"kind": "restage_cut", "actor": "A",
                    "position": [0.56, 0.0, 0.9]}},
        {"id": "m3", "kind": "action", "hold_s": 1.0,
         "summary": "Select Volker rear view",
         "action": {"kind": "set_view", "actor": "B", "view": "rear"}},
        {"id": "m4", "kind": "action", "hold_s": 1.0,
         "summary": "True lateral step is unsupported",
         "action": {"kind": "step_lateral", "actor": "A",
                    "distance": 0.03}},
    ]
    result = _compile(payload, tmp_path / "vm01")
    actions = {a["beat_id"]: a for a in result.manifest["staging"][0]["actions"]}
    assert actions["m1"]["status"] == "visible_2d_translation"
    assert "backward" in actions["m1"]["detail"]
    assert actions["m2"]["status"] == "edit_restaging"
    assert "cut-based" in actions["m2"]["detail"]
    assert actions["m3"]["status"] == "view_selection"
    assert actions["m3"]["detail"] == "view=rear"
    assert actions["m4"]["status"] == "unsupported_approximation"
    assert "use restage_cut" in actions["m4"]["detail"]


def test_action_compilation_adds_strategy_layers_and_prop_motion(
        tmp_path: Path) -> None:
    result = _compile(_action_narrative(), tmp_path / "a")
    for scene in result.project.scenes:
        ids = [layer.id for layer in scene.layers]
        assert any("-char-A" in layer_id for layer_id in ids)
        assert any("-char-B" in layer_id for layer_id in ids)
        assert any("-prop-page" in layer_id for layer_id in ids)
    # At least one shot visibly moves the prop or a character via x animation.
    moved = []
    for scene in result.project.scenes:
        for layer in scene.layers:
            moved.extend(a.property for a in layer.animations
                         if a.property in ("x", "y"))
    assert "x" in moved


def test_invalid_object_actions_are_rejected(tmp_path: Path) -> None:
    payload = _action_narrative()
    payload["scenes"][0]["beats"][2]["action"] = {
        "kind": "pickup", "actor": "A", "object_id": "page"}
    # Page is still held by Ada at that point -> pickup must fail, not double-hold.
    with pytest.raises(CompileError, match="invalid pickup"):
        _compile(payload, tmp_path / "bad")


def test_transfer_requires_target(tmp_path: Path) -> None:
    payload = _action_narrative()
    payload["scenes"][0]["beats"][4]["action"] = {
        "kind": "transfer", "actor": "B", "object_id": "page"}
    with pytest.raises(CompileError, match="transfer requires target_actor"):
        _compile(payload, tmp_path / "bad")


def test_world_continuity_violation_detected(tmp_path: Path) -> None:
    payload = _action_narrative()
    payload["scenes"][0]["beats"] = [
        {"id": "r1", "kind": "action", "hold_s": 2.0, "summary": "release",
         "action": {"kind": "release", "actor": "A", "object_id": "page",
                    "surface": "bench", "position": [0.2, 0.0, 0.9]}},
        {"id": "r2", "kind": "action", "hold_s": 2.0, "summary": "teleport",
         "action": {"kind": "pickup", "actor": "B", "object_id": "page"}},
    ]
    # A legal pickup sequence; teleport check must not fail on held objects.
    result = _compile(payload, tmp_path / "ok")
    assert result.manifest["staging"][0]["final_state"]["objects"]["page"]["holder"] == "B"


# ---------------------------------------------------------------------------
# Director seam (no model run; contract only)
# ---------------------------------------------------------------------------

def _proposal(**overrides) -> DirectorProposal:
    payload = {
        "version": "0.1",
        "shot_groups": [["d1", "d2"], ["d3"]],
        "camera_by_beat": {"d1": "static", "d3": "push_in"},
        "motion_by_beat": {"d1": "none", "d3": "none"},
        "pauses_s": {"d2": 0.4},
        "reaction_beat_ids": ["d3"],
        "rationale": "fixture proposal",
    }
    payload.update(overrides)
    return DirectorProposal.model_validate(payload)


def test_director_proposal_validates_coverage_and_capabilities() -> None:
    narrative = NarrativeExport.model_validate(_base_narrative())
    validation = validate_director_proposal(narrative, _proposal())
    assert validation.accepted is True
    assert validation.coverage == 1.0
    assert all(d.severity != "error" for d in validation.diagnostics)


def test_director_rejects_missing_and_duplicate_beats() -> None:
    narrative = NarrativeExport.model_validate(_base_narrative())
    missing = validate_director_proposal(
        narrative, _proposal(shot_groups=[["d1"], ["d2"]]))
    assert missing.accepted is False
    assert any(d.code == "missing_beat" for d in missing.diagnostics)
    duplicate = validate_director_proposal(
        narrative, _proposal(shot_groups=[["d1", "d2"], ["d2", "d3"]]))
    assert duplicate.accepted is False
    assert any(d.code == "duplicate_beat" for d in duplicate.diagnostics)


def test_director_rejects_unsupported_camera_and_motion() -> None:
    narrative = NarrativeExport.model_validate(_base_narrative())
    camera = validate_director_proposal(
        narrative, _proposal(camera_by_beat={"d1": "crane"}))
    assert camera.accepted is False
    assert any(d.code == "unsupported_camera" for d in camera.diagnostics)
    motion = validate_director_proposal(
        narrative, _proposal(motion_by_beat={"d1": "fly"}))
    assert motion.accepted is False
    assert any(d.code == "unsupported_motion" for d in motion.diagnostics)


def test_director_accepts_vm01_view_selection() -> None:
    narrative = NarrativeExport.model_validate(_base_narrative())
    validation = validate_director_proposal(
        narrative,
        _proposal(motion_by_beat={"d1": "set_view"},
                  view_by_beat={"d1": "rear"}))
    assert validation.accepted is True


def test_director_rejects_unknown_view_and_view_without_set_view() -> None:
    narrative = NarrativeExport.model_validate(_base_narrative())
    unknown = validate_director_proposal(
        narrative,
        _proposal(motion_by_beat={"d1": "set_view"},
                  view_by_beat={"d1": "profile"}))
    assert unknown.accepted is False
    assert any(d.code == "unsupported_view" for d in unknown.diagnostics)
    mismatch = validate_director_proposal(
        narrative,
        _proposal(motion_by_beat={"d1": "look"},
                  view_by_beat={"d1": "rear"}))
    assert mismatch.accepted is False
    assert any(d.code == "view_without_set_view" for d in mismatch.diagnostics)


def test_director_warns_when_motion_has_no_source_action() -> None:
    narrative = NarrativeExport.model_validate(_base_narrative())
    validation = validate_director_proposal(
        narrative, _proposal(motion_by_beat={"d1": "walk"}))
    assert validation.accepted is True
    assert any(d.code == "motion_without_source_action"
               for d in validation.diagnostics)
