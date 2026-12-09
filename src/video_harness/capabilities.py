"""VIDEO-HARNESS VH-01: shared capability vocabulary.

A capability is a dotted string ``"<domain>.<task>"`` naming something a
model can do. Registration against this vocabulary is a *declaration* — it
does not imply an executable adapter exists (see registry.QualificationStatus).
Unknown capability strings are rejected at the registry boundary so typos
and wishful thinking fail loudly instead of silently entering the corpus.
"""

from __future__ import annotations

from enum import StrEnum


class KnownCapability(StrEnum):
    IMAGE_TEXT_TO_IMAGE = "image.text_to_image"
    IMAGE_EDGE_TO_IMAGE = "image.edge_to_image"
    IMAGE_DEPTH_TO_IMAGE = "image.depth_to_image"
    IMAGE_COLORIZE = "image.colorize"
    IMAGE_STYLE_TRANSFER = "image.style_transfer"
    IMAGE_INPAINT = "image.inpaint"
    IMAGE_UPSCALE = "image.upscale"
    VISION_SEGMENTATION = "vision.segmentation"
    VISION_DEPTH = "vision.depth"
    VISION_SURFACE_NORMALS = "vision.surface_normals"
    VISION_POSE = "vision.pose"
    VISION_SEMANTIC_EVALUATION = "vision.semantic_evaluation"
    VIDEO_TEXT_TO_VIDEO = "video.text_to_video"
    VIDEO_IMAGE_TO_VIDEO = "video.image_to_video"
    VIDEO_CONDITIONED_GENERATION = "video.conditioned_generation"
    VIDEO_FRAME_INTERPOLATION = "video.frame_interpolation"
    AUDIO_TEXT_TO_SPEECH = "audio.text_to_speech"
    AUDIO_SOUND_GENERATION = "audio.sound_generation"
    AUDIO_MUSIC_GENERATION = "audio.music_generation"
    AUDIO_LIP_SYNC = "audio.lip_sync"
    REASONING_PLAN = "reasoning.plan"
    REASONING_DIAGNOSE = "reasoning.diagnose"
    REASONING_SELECT = "reasoning.select"
    REASONING_CORRECT = "reasoning.correct"


CAPABILITY_DESCRIPTIONS: dict[str, str] = {
    "image.text_to_image": "Generate an image from a text prompt.",
    "image.edge_to_image": "Generate an image conditioned on an edge/structure map.",
    "image.depth_to_image": "Generate an image conditioned on a depth map.",
    "image.colorize": "Add natural colour to a grayscale image.",
    "image.style_transfer": "Restyle an image while keeping composition and subjects.",
    "image.inpaint": "Fill a masked region of an image.",
    "image.upscale": "Increase image resolution.",
    "vision.segmentation": "Dense per-pixel class map of an image.",
    "vision.depth": "Per-pixel depth estimation of an image.",
    "vision.surface_normals": "Per-pixel surface-normal estimation of an image.",
    "vision.pose": "Human/character pose estimation from an image or frame.",
    "vision.semantic_evaluation": "Model-judged quality/semantic scoring of media.",
    "video.text_to_video": "Generate a video from a text prompt.",
    "video.image_to_video": "Animate a still image into a video.",
    "video.conditioned_generation": "Generate video conditioned on structural inputs.",
    "video.frame_interpolation": "Interpolate intermediate frames between keyframes.",
    "audio.text_to_speech": "Synthesize speech from text.",
    "audio.sound_generation": "Generate sound effects or foley.",
    "audio.music_generation": "Generate music.",
    "audio.lip_sync": "Synchronize mouth/face motion to speech audio.",
    "reasoning.plan": "Produce structured production plans from intent.",
    "reasoning.diagnose": "Diagnose weaknesses in a production or component.",
    "reasoning.select": "Select between candidate productions.",
    "reasoning.correct": "Propose targeted corrections for a diagnosed fault.",
}


def vocabulary() -> list[str]:
    """All registered capability strings, sorted."""
    return sorted(item.value for item in KnownCapability)


def describe(capability: str) -> str:
    """One-line description, or '' for unknown strings."""
    return CAPABILITY_DESCRIPTIONS.get(capability, "")
