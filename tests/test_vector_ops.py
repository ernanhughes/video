"""VS-03: operation compiler, editability and Vector Arena tests."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from video_harness.arena import ArenaStore, rank_advisory
from video_harness.vector import (VectorRevision, sha256_text,
                                  validate_component_map, validate_svg_text)
from video_harness.vector_arena import (add_vector_candidate,
                                        measure_editability)
from video_harness.vector_ops import (GraphicalOperation, compile_operations)


def _ops() -> list[GraphicalOperation]:
    payload = [
        {"op": "create_group", "params": {"id": "character", "role": "root"}},
        {"op": "create_group", "params": {"id": "torso", "parent": "character", "role": "torso"}},
        {"op": "create_group", "params": {"id": "costume", "parent": "character", "role": "costume"}},
        {"op": "create_group", "params": {"id": "head", "parent": "character", "role": "head"}},
        {"op": "create_group", "params": {"id": "emblem", "parent": "character", "role": "emblem"}},
        {"op": "create_group", "params": {"id": "label", "parent": "character", "role": "text"}},
        {"op": "add_rect", "params": {"id": "torso-shape", "group": "torso",
                                      "x": 50, "y": 80, "width": 100, "height": 140,
                                      "fill": "#5878A0", "stroke": "#2C405A"}},
        {"op": "add_rect", "params": {"id": "coat", "group": "costume",
                                      "x": 45, "y": 90, "width": 110, "height": 130,
                                      "fill": "#2F4C6A"}},
        {"op": "add_circle", "params": {"id": "face", "group": "head",
                                        "cx": 100, "cy": 55, "r": 30,
                                        "fill": "#E8D2BE"}},
        {"op": "add_circle", "params": {"id": "disc", "group": "emblem",
                                        "cx": 100, "cy": 120, "r": 10,
                                        "fill": "#D8C84A"}},
        {"op": "add_text", "params": {"id": "name", "group": "label",
                                      "x": 100, "y": 240, "text": "AVERY",
                                      "font_size": 18, "fill": "#FFFFFF"}},
        {"op": "set_anchor", "params": {"component": "costume",
                                        "name": "chest", "x": 100, "y": 120}},
    ]
    return [GraphicalOperation.model_validate(item) for item in payload]


def test_compile_operations_valid_and_deterministic() -> None:
    first = compile_operations(_ops(), asset_id="CHAR-OPS", width=200, height=260)
    assert first.ok, first.diagnostics
    assert first.svg
    assert first.component_map is not None
    assert first.metrics["groups"] >= 5
    assert first.component_map.source_sha256 == sha256_text(first.svg)
    assert validate_svg_text(first.svg).ok
    assert validate_component_map(first.svg, first.component_map).ok
    second = compile_operations(_ops(), asset_id="CHAR-OPS", width=200, height=260)
    assert second.svg == first.svg
    assert second.source_sha256 == first.source_sha256


@pytest.mark.parametrize("op,needle", [
    ({"op": "eval", "params": {}}, "unknown operation"),
    ({"op": "create_group", "params": {"id": "bad id"}}, "invalid group id"),
    ({"op": "add_rect", "params": {"id": "x", "group": "ghost", "x": 0,
                                   "y": 0, "width": 1, "height": 1,
                                   "fill": "#fff"}}, "unknown group"),
    ({"op": "set_fill", "params": {"target": "ghost", "color": "#fff"}},
     "unknown target"),
])
def test_invalid_operations_rejected(op, needle) -> None:
    result = compile_operations(
        [GraphicalOperation.model_validate(op)], asset_id="BAD")
    assert not result.ok
    assert any(needle in diagnostic for diagnostic in result.diagnostics)


def test_unexpected_fields_rejected() -> None:
    result = compile_operations([
        GraphicalOperation.model_validate(
            {"op": "create_group", "params": {"id": "g", "python": "x"}})
    ], asset_id="BAD")
    assert not result.ok
    assert any("unexpected fields" in d for d in result.diagnostics)


def test_set_text_and_visibility_operations() -> None:
    ops = _ops() + [
        {"op": "set_text", "params": {"target": "name", "text": "BEA"}},
        {"op": "set_visibility", "params": {"target": "emblem", "visible": False}},
    ]
    result = compile_operations(
        [GraphicalOperation.model_validate(o) for o in ops], asset_id="CHAR-OPS")
    assert result.ok, result.diagnostics
    assert "BEA" in result.svg
    assert 'display="none"' in result.svg


def test_editability_locality() -> None:
    compiled = compile_operations(_ops(), asset_id="CHAR-OPS")
    assert compiled.ok, compiled.diagnostics
    assert compiled.component_map is not None
    edits = [
        VectorRevision(asset_id="CHAR-OPS", component_id="costume",
                       op="recolour",
                       params={"attribute": "fill", "color": "#8A4A5A"}),
        VectorRevision(asset_id="CHAR-OPS", component_id="emblem",
                       op="visibility", params={"visible": False}),
    ]
    result = measure_editability(compiled.svg, compiled.component_map, edits)
    assert result["ok"], result
    assert result["successful"] == 2
    assert result["outside_change_total"] == 0


def test_vector_arena_reuses_shot_arena_and_keeps_invalid_last(tmp_path: Path) -> None:
    store = ArenaStore(tmp_path / "arena")
    candidate_set = store.create("vs03-demo", spec={"objective": "character"})
    compiled = compile_operations(_ops(), asset_id="CHAR-OPS")
    assert compiled.ok
    requirements = [
        {"id": "head-group", "present": True, "evidence": "head group"},
        {"id": "costume-group", "present": True, "evidence": "costume group"},
    ]
    add_vector_candidate(
        store, candidate_set, candidate_id="valid-ops",
        artifact_path=tmp_path / "valid.svg", svg_text=compiled.svg,
        compiled=compiled, approach="operations", model_id="fixture",
        requirements=requirements,
        editability={"ok": True, "outside_change_total": 0})
    invalid = compiled.model_copy(update={
        "ok": False, "diagnostics": ["unsafe document"]})
    add_vector_candidate(
        store, candidate_set, candidate_id="invalid-ops",
        artifact_path=tmp_path / "invalid.svg", svg_text=compiled.svg,
        compiled=invalid, approach="direct-svg", model_id="fixture",
        requirements=requirements)
    ranking = rank_advisory(candidate_set)
    assert [entry.candidate_id for entry in ranking] == [
        "valid-ops", "invalid-ops"]
    stored = store.load("vs03-demo")
    assert stored.assessments["valid-ops"].representation == "vector"
    assert stored.assessments["valid-ops"].pass_rate == 1.0
    assert stored.assessments["invalid-ops"].vector_metrics


def test_invalid_colour_rejected_after_group_exists() -> None:
    ops = [
        GraphicalOperation.model_validate(
            {"op": "create_group", "params": {"id": "head"}}),
        GraphicalOperation.model_validate(
            {"op": "add_circle", "params": {"id": "c", "group": "head",
                                            "cx": 1, "cy": 1, "r": 2,
                                            "fill": "javascript:1"}}),
    ]
    result = compile_operations(ops, asset_id="BAD")
    assert not result.ok
    assert any("invalid fill" in d for d in result.diagnostics)


def test_invalid_transform_rejected_after_group_exists() -> None:
    ops = [
        GraphicalOperation.model_validate(
            {"op": "create_group", "params": {"id": "torso"}}),
        GraphicalOperation.model_validate(
            {"op": "set_transform", "params": {"target": "torso",
                                               "transform": "skewX(10)"}}),
    ]
    result = compile_operations(ops, asset_id="BAD")
    assert not result.ok
    assert any("not allowed" in d for d in result.diagnostics)


def test_editability_allows_target_descendants() -> None:
    ops = [
        GraphicalOperation.model_validate(
            {"op": "create_group", "params": {"id": "root"}}),
        GraphicalOperation.model_validate(
            {"op": "create_group", "params": {"id": "child", "parent": "root"}}),
        GraphicalOperation.model_validate(
            {"op": "add_circle", "params": {"id": "dot", "group": "child",
                                            "cx": 10, "cy": 10, "r": 5,
                                            "fill": "#112233"}}),
    ]
    compiled = compile_operations(ops, asset_id="NESTED")
    assert compiled.ok, compiled.diagnostics
    result = measure_editability(
        compiled.svg, compiled.component_map,
        [VectorRevision(asset_id="NESTED", component_id="root",
                        op="recolour", params={"attribute": "fill",
                                               "color": "#445566"})])
    assert result["ok"], result
    assert result["outside_change_total"] == 0
