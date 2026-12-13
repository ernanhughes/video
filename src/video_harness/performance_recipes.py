"""VS-06: minimal reusable performance recipes.

A recipe coordinates existing channels (gaze, head, torso, arms, mouth,
expression). It is an authored overlay on an actor pose, not a new animation
representation and not a claim about perceived emotion.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from video_harness.vector_actor import VectorPose

RECIPE_VERSION = "vs06-recipes/0.2"


@dataclass(frozen=True)
class Recipe:
    id: str
    capability: str
    intended_emotion: str
    rotations: dict[str, float]
    expression: str
    mouth_open: float = 0.0
    mouth_curve: float = 0.0
    eye_open: float = 1.0
    eyebrow_height: float = 0.0
    eyebrow_tilt: float = 0.0
    gaze: tuple[float, float] | None = None
    root: tuple[float, float] = (0.0, 0.0)
    observable: tuple[str, ...] = field(default_factory=tuple)
    limitations: str = ""


RECIPES: dict[str, Recipe] = {
    "attentive_listening": Recipe(
        id="attentive_listening", capability="listening",
        intended_emotion="attention",
        rotations={"head-joint": 2.0, "torso-joint": 1.0},
        expression="neutral", gaze=(0.0, 0.0),
        observable=("head turn", "gaze held on speaker", "still mouth"),
        limitations="no breathing variation unless the base pose adds it"),
    "guarded_listening": Recipe(
        id="guarded_listening", capability="listening",
        intended_emotion="caution",
        rotations={"head-joint": 3.0, "torso-joint": -2.0,
                   "arm-left-upper": 10.0, "arm-right-upper": -10.0},
        expression="tense", gaze=(0.0, 0.0),
        observable=("head turn", "tense mouth", "slightly raised arms"),
        limitations="arms remain cutout groups; no hand guarding"),
    "discovery": Recipe(
        id="discovery", capability="reaction",
        intended_emotion="surprise",
        rotations={"head-joint": -4.0, "torso-joint": -2.0},
        expression="surprised", mouth_open=0.35, gaze=(0.0, 0.0),
        observable=("head recoil", "raised eyebrows", "open mouth"),
        limitations="no startle timing curve beyond caller weight"),
    "concern": Recipe(
        id="concern", capability="reaction",
        intended_emotion="concern",
        rotations={"head-joint": 4.0, "torso-joint": -1.0},
        expression="concerned", gaze=(0.0, 0.0),
        observable=("eyebrow angle", "head tilt", "still mouth"),
        limitations="no physiological stress channels"),
    "concealed_fear": Recipe(
        id="concealed_fear", capability="reaction",
        intended_emotion="fear held under control",
        rotations={"head-joint": -6.0, "torso-joint": -4.0,
                   "arm-left-upper": 30.0, "arm-right-upper": -30.0,
                   "arm-left-fore": 20.0, "arm-right-fore": -20.0},
        expression="tense", gaze=(0.0, 0.0),
        observable=("lean back", "raised guard", "tense mouth"),
        limitations="no trembling or gaze aversion unless parameterised"),
    "hesitation": Recipe(
        id="hesitation", capability="action",
        intended_emotion="uncertainty",
        rotations={"head-joint": -2.0, "torso-joint": 1.0,
                   "arm-left-upper": 8.0, "arm-right-upper": -8.0},
        expression="concerned", gaze=(0.0, 0.0),
        observable=("partial arm lift", "head check", "shifted gaze"),
        limitations="does not add a stepping conflict"),
    "reassurance": Recipe(
        id="reassurance", capability="reaction",
        intended_emotion="relief",
        rotations={"head-joint": 1.0, "torso-joint": 1.0},
        expression="happy", gaze=(0.0, 0.0),
        observable=("smile", "small head nod"),
        limitations="no dialogue change or breathing cadence"),
    "analytical_composure": Recipe(
        id="analytical_composure", capability="facial_performance",
        intended_emotion="controlled analytical focus",
        rotations={"head-joint": 1.5, "torso-joint": 0.5},
        expression="neutral", eye_open=0.86, eyebrow_height=0.0,
        eyebrow_tilt=0.0, mouth_curve=0.0, gaze=(2.0, 0.4),
        observable=("level gaze", "steady brows", "still mouth"),
        limitations="no cognitive-load or breathing model"),
    "growing_unease": Recipe(
        id="growing_unease", capability="facial_performance",
        intended_emotion="unease held under professional control",
        rotations={"head-joint": 3.0, "torso-joint": -1.0},
        expression="concerned", eye_open=1.08, eyebrow_height=2.0,
        eyebrow_tilt=6.0, mouth_curve=-0.18, gaze=(1.0, 0.8),
        observable=("raised inner brows", "slightly widened eyes",
                    "downturned mouth", "gaze drift"),
        limitations="no micro-expression timing or physiological stress"),
    "concealed_disagreement": Recipe(
        id="concealed_disagreement", capability="facial_performance",
        intended_emotion="disagreement withheld",
        rotations={"head-joint": -2.0, "torso-joint": -1.5},
        expression="tense", eye_open=0.72, eyebrow_height=-1.0,
        eyebrow_tilt=-8.0, mouth_curve=-0.45, gaze=(-1.5, 0.5),
        observable=("lowered brows", "narrowed eyes", "tense mouth",
                    "gaze aversion"),
        limitations="no jaw or lip articulation"),
    "controlled_tension": Recipe(
        id="controlled_tension", capability="facial_performance",
        intended_emotion="tension without overt display",
        rotations={"head-joint": 2.0, "torso-joint": 0.0},
        expression="tense", eye_open=0.80, eyebrow_height=1.0,
        eyebrow_tilt=4.0, mouth_curve=-0.30, gaze=(1.5, 0.5),
        observable=("narrowed eyes", "flat tense mouth", "held head"),
        limitations="no tremor or breath channel"),
    "discomfort": Recipe(
        id="discomfort", capability="facial_performance",
        intended_emotion="discomfort",
        rotations={"head-joint": 4.5, "torso-joint": -2.0},
        expression="concerned", eye_open=0.92, eyebrow_height=3.0,
        eyebrow_tilt=10.0, mouth_curve=-0.40, gaze=(-1.0, 0.9),
        observable=("raised inner brows", "downturned mouth",
                    "head pull-back"),
        limitations="no blush, swallow or other physiological channel"),
}


def apply_recipe(base: VectorPose, recipe_id: str, *,
                 weight: float = 1.0,
                 gaze: tuple[float, float] | None = None) -> VectorPose:
    if recipe_id not in RECIPES:
        raise KeyError(f"unknown performance recipe {recipe_id!r}")
    recipe = RECIPES[recipe_id]
    weight = max(0.0, min(1.0, weight))
    rotations = dict(base.rotations)
    for joint, angle in recipe.rotations.items():
        rotations[joint] = rotations.get(joint, 0.0) + angle * weight
    target_gaze = gaze if gaze is not None else recipe.gaze or (0.0, 0.0)
    current_gaze = base.gaze
    blended_gaze = [current_gaze[0] + (target_gaze[0] - current_gaze[0]) * weight,
                    current_gaze[1] + (target_gaze[1] - current_gaze[1]) * weight]
    mouth = base.mouth_open + (recipe.mouth_open - base.mouth_open) * weight
    return VectorPose(
        root=[base.root[0] + recipe.root[0] * weight,
              base.root[1] + recipe.root[1] * weight],
        rotations=rotations,
        expression=recipe.expression if weight >= 0.5 else base.expression,
        mouth_open=max(0.0, min(1.0, mouth)),
        mouth_curve=base.mouth_curve + (
            recipe.mouth_curve - base.mouth_curve) * weight,
        eye_open=base.eye_open + (recipe.eye_open - base.eye_open) * weight,
        eyebrow_height=base.eyebrow_height + (
            recipe.eyebrow_height - base.eyebrow_height) * weight,
        eyebrow_tilt=base.eyebrow_tilt + (
            recipe.eyebrow_tilt - base.eyebrow_tilt) * weight,
        emblem_visible=base.emblem_visible,
        gaze=blended_gaze,
    )


def recipe_manifest() -> dict:
    return {
        "schema_version": RECIPE_VERSION,
        "recipes": [
            {"id": recipe.id, "capability": recipe.capability,
             "intended_emotion": recipe.intended_emotion,
             "channels": {"rotations": recipe.rotations,
                          "expression": recipe.expression,
                          "mouth_open": recipe.mouth_open,
                          "mouth_curve": recipe.mouth_curve,
                          "eye_open": recipe.eye_open,
                          "eyebrow_height": recipe.eyebrow_height,
                          "eyebrow_tilt": recipe.eyebrow_tilt,
                          "gaze": recipe.gaze},
             "observable": list(recipe.observable),
             "limitations": recipe.limitations}
            for recipe in RECIPES.values()
        ],
        "note": "intended emotion is authored; perceived emotion is not "
                "measured by this module",
    }
