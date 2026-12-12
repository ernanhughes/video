"""VS-06 performance recipes."""

from __future__ import annotations

import pytest

from video_harness.performance_recipes import (RECIPES, apply_recipe,
                                               recipe_manifest)
from video_harness.vector_actor import VectorPose


def test_recipe_manifest_is_unique_and_versioned() -> None:
    manifest = recipe_manifest()
    ids = [item["id"] for item in manifest["recipes"]]
    assert len(ids) == len(set(ids))
    assert "attentive_listening" in ids
    assert "concealed_fear" in ids
    assert manifest["schema_version"].startswith("vs06-recipes/")


def test_listening_recipe_moves_gaze_without_opening_mouth() -> None:
    base = VectorPose(gaze=[0.0, 0.0])
    result = apply_recipe(base, "attentive_listening", weight=1.0,
                          gaze=(-2.0, 0.5))
    assert result.gaze == [-2.0, 0.5]
    assert result.mouth_open <= 0.05
    assert result.rotations["head-joint"] == 2.0


def test_concealed_fear_raises_guard_and_tense_mouth() -> None:
    result = apply_recipe(VectorPose(), "concealed_fear", weight=1.0)
    assert result.expression == "tense"
    assert result.rotations["arm-left-upper"] == 30.0
    assert result.rotations["arm-right-upper"] == -30.0


def test_weight_zero_is_identity() -> None:
    base = VectorPose(rotations={"head-joint": 4.0}, gaze=[1.0, 1.0])
    result = apply_recipe(base, "concealed_fear", weight=0.0)
    assert result.rotations["head-joint"] == 4.0
    assert result.expression == base.expression


def test_unknown_recipe_rejected() -> None:
    with pytest.raises(KeyError):
        apply_recipe(VectorPose(), "not-a-recipe")


def test_all_recipe_expressions_are_supported() -> None:
    allowed = {"neutral", "concerned", "surprised", "speaking", "happy",
               "tense"}
    assert all(recipe.expression in allowed for recipe in RECIPES.values())
