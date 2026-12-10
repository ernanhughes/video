"""VIDEO-HARNESS VH-01: read-only local model discovery.

Discovery inspects explicit, configurable roots — never the whole machine —
and never downloads, modifies, loads, or runs inference with anything it
finds. Every finding is a filesystem fact (paths that exist, scripts that
are present, checkpoint files recorded by the Hub cache layout). Claimed
model abilities come only from the repository's own shipped interface
files, which discovery records as evidence references; loading a model to
"see what it does" is forbidden here.

Default roots (overridable by the caller / CLI flags):

- Jeveration install: ``C:/tools/Jeveration``
- Hugging Face cache: ``C:/huggingface_models/hub``
- Video research tooling: ``<repo>/.tools`` and ``<repo>/tools/anime05``
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from pydantic import BaseModel, Field

from .capabilities import KnownCapability
from .registry import (
    AvailabilityStatus,
    CheckpointRef,
    ExecutionEnvironment,
    LicenseInfo,
    ModelEntry,
    QualificationStatus,
    ResourceRequirements,
)


DEFAULT_JEVERATION_ROOT = Path("C:/tools/Jeveration")
DEFAULT_HF_HUB_ROOT = Path("C:/huggingface_models/hub")

# Verified against C:/tools/Jeveration/jeveration/config.py and the shipped
# CLI scripts (generate.py, image_to_image.py, dense_predict.py). Kept here —
# not inferred — so a future Jeveration version with a different surface
# fails visibly against these pins instead of silently widening the claim.
JEVERATION_I2I_TASKS = ("hed", "depth", "colorize", "anime", "ghibli", "watercolor")
JEVERATION_DENSE_TASKS = ("seg", "depth", "normal")
JEVERATION_NATIVE_RESOLUTION = [512, 512]


class HubModel(BaseModel):
    repo_id: str
    cache_dir: str
    revisions: list[str] = Field(default_factory=list)


@dataclass
class DiscoveryReport:
    entries: list[ModelEntry] = field(default_factory=list)
    hub_models: list[HubModel] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)


def _read_text(path: Path) -> str | None:
    try:
        return path.read_text(encoding="utf-8")
    except OSError:
        return None


def _hub_revisions(hub_root: Path, repo_dir: str) -> list[str]:
    snapshots = hub_root / repo_dir / "snapshots"
    if not snapshots.is_dir():
        return []
    return sorted(entry.name for entry in snapshots.iterdir() if entry.is_dir())


def discover_jeveration(
    installation: Path = DEFAULT_JEVERATION_ROOT,
    hub_root: Path = DEFAULT_HF_HUB_ROOT,
) -> ModelEntry | None:
    """Describe the Jeveration install if present, else None.

    Pure path inspection: which shipped scripts exist, whether the private
    venv interpreter exists, which checkpoint revision the Hub cache holds.
    """
    if not installation.is_dir():
        return None
    scripts = {
        "generate.py": "image.text_to_image",
        "image_to_image.py": "image.edge_to_image/image.depth_to_image/image.colorize/image.style_transfer",
        "dense_predict.py": "vision.segmentation/vision.depth/vision.surface_normals",
        "app.py": "gradio demo (not a harness interface)",
    }
    present = [name for name in scripts if (installation / name).is_file()]
    missing = [name for name in scripts if name not in present]
    venv_python = installation / ".venv" / "Scripts" / "python.exe"
    evidence = [
        f"installation dir: {installation}",
        f"shipped scripts present: {sorted(present)}",
    ]
    if missing:
        evidence.append(f"shipped scripts absent: {sorted(missing)}")
    evidence.append(
        f"private venv interpreter: {venv_python} "
        f"({'present' if venv_python.is_file() else 'absent'})"
    )
    license_name: str | None = None
    license_text = _read_text(installation / "LICENSE")
    if license_text is not None:
        first_line = license_text.strip().splitlines()[0] if license_text.strip() else ""
        license_name = first_line[:120] or "LICENSE present (unparsed)"
        evidence.append("LICENSE file present")
    revisions = _hub_revisions(hub_root, "models--linlinlinlinsdada--Jeveration")
    revision = revisions[-1] if revisions else None
    if revision:
        evidence.append(f"hub revision: {revision}")
    else:
        evidence.append("hub revision: unknown (no cached snapshots)")
    availability = (
        AvailabilityStatus.INSTALLED
        if {"generate.py", "image_to_image.py", "dense_predict.py"}.issubset(set(present))
        else AvailabilityStatus.UNKNOWN
    )
    return ModelEntry(
        id="jeveration-local",
        name="Jeveration (local install)",
        family="jeveration",
        adapter=None,
        checkpoint=CheckpointRef(
            repo="linlinlinlinsdada/Jeveration",
            revision=revision,
            files=["jeveration.pt", "decoder512.pt", "source_decoder512.pt"],
        ),
        installation=str(installation),
        execution=ExecutionEnvironment(
            mode="isolated_process",
            device="cuda",
            python=str(venv_python) if venv_python.is_file() else None,
        ),
        capabilities=[
            KnownCapability.IMAGE_TEXT_TO_IMAGE,
            KnownCapability.IMAGE_EDGE_TO_IMAGE,
            KnownCapability.IMAGE_DEPTH_TO_IMAGE,
            KnownCapability.IMAGE_COLORIZE,
            KnownCapability.IMAGE_STYLE_TRANSFER,
            KnownCapability.VISION_SEGMENTATION,
            KnownCapability.VISION_DEPTH,
            KnownCapability.VISION_SURFACE_NORMALS,
        ],
        capability_notes={
            "vision.segmentation": "Dense models trained for indoor scenes "
            "(NYUv2-style, 13 classes); non-indoor use is unqualified.",
            "vision.depth": "Dense models trained for indoor scenes "
            "(NYUv2-style); non-indoor use is unqualified.",
            "vision.surface_normals": "Dense models trained for indoor scenes "
            "(NYUv2-style); non-indoor use is unqualified.",
        },
        inputs=["text prompt", "edge map + caption", "depth map + caption",
                "grayscale image", "photo + style task", "photo (dense)"],
        outputs=["512x512 image", "seg/depth/normal maps"],
        supported_dimensions=[list(JEVERATION_NATIVE_RESOLUTION)],
        resources=ResourceRequirements(
            measured=False,
            notes="No genuine VRAM/time measurement yet; do not infer from model size.",
        ),
        license=LicenseInfo(name=license_name, notes="Verify before any redistribution."),
        availability=availability,
        qualification=QualificationStatus.UNQUALIFIED,
        evidence_refs=evidence,
        notes=(
            "Owner smoke-tested image generation outside the harness. "
            "Dense tasks target indoor scenes (NYUv2-style, 13 classes). "
            "I2I tasks verified in source: " + ", ".join(JEVERATION_I2I_TASKS) + ". "
            "Dense tasks verified in source: " + ", ".join(JEVERATION_DENSE_TASKS) + "."
        ),
    )


DEFAULT_QWEN_VL_DIRNAME = ".tools/anime05/models/Qwen2.5-VL-3B-Instruct"


def discover_qwen_vl(repo_root: Path) -> ModelEntry | None:
    """Describe the local Qwen2.5-VL copy if present, else None.

    Declaration only (adapter=None): the weights existing does not imply
    an integrated adapter. Pure path inspection, no imports, no inference.
    """
    installation = repo_root / DEFAULT_QWEN_VL_DIRNAME
    if not installation.is_dir():
        return None
    weights = sorted(path.name for path in installation.glob("*.safetensors"))
    evidence = [f"installation dir (research-local): {installation}"]
    evidence.append(f"weight shards present: {weights}" if weights
                    else "weight shards: none found")
    config_present = (installation / "config.json").is_file()
    evidence.append(f"config.json: {'present' if config_present else 'absent'}")
    return ModelEntry(
        id="qwen-vl-local",
        name="Qwen2.5-VL-3B (local research copy)",
        family="qwen2_5_vl",
        adapter=None,
        checkpoint=CheckpointRef(
            repo="local:" + DEFAULT_QWEN_VL_DIRNAME,
            revision=None,
            files=weights,
        ),
        installation=str(installation),
        execution=ExecutionEnvironment(mode="isolated_process", device="cuda"),
        capabilities=[KnownCapability.VISION_SEMANTIC_EVALUATION],
        inputs=["image", "neutral observation prompt"],
        outputs=["typed JSON observation"],
        supported_dimensions=None,
        resources=ResourceRequirements(
            measured=False,
            notes="~7 GB bf16 weights; no genuine execution profile yet.",
        ),
        license=LicenseInfo(notes="Verify upstream license before any redistribution."),
        availability=AvailabilityStatus.INSTALLED if weights and config_present
        else AvailabilityStatus.UNKNOWN,
        qualification=QualificationStatus.UNQUALIFIED,
        evidence_refs=evidence,
        notes=("Research copy from the ANIME-05 bench (tools/anime05/vlm_score.py). "
               "Blind observation + deterministic alignment; never shown benchmark targets."),
    )


def discover_huggingface_hub(root: Path = DEFAULT_HF_HUB_ROOT) -> list[HubModel]:
    """List cached Hub repositories (directory names + snapshot revisions)."""
    found: list[HubModel] = []
    if not root.is_dir():
        return found
    for child in sorted(root.iterdir()):
        if not child.is_dir() or not child.name.startswith("models--"):
            continue
        repo_id = child.name[len("models--"):].replace("--", "/")
        revisions = []
        snapshots = child / "snapshots"
        if snapshots.is_dir():
            revisions = sorted(entry.name for entry in snapshots.iterdir() if entry.is_dir())
        found.append(HubModel(repo_id=repo_id, cache_dir=str(child), revisions=revisions))
    return found


def discover_research_tool_models(repo_root: Path) -> tuple[list[str], list[str]]:
    """Record model paths referenced by the ANIME-05 bench scripts and the
    local-only model/tooling directories. Returns (present, referenced)."""
    referenced = [
        ".tools/anime05/models/sd15",
        ".tools/anime05/models/animatediff-motion-adapter-v1-5",
        ".tools/anime05/models/Qwen2.5-VL-3B-Instruct",
        ".tools/anime05/models/Wan2.1-T2V-1.3B-Diffusers",
        ".tools/anime05/models/Wan2.1-VACE-1.3B-diffusers",
        ".tools/blender-4.5.16-windows-x64",
    ]
    present = [rel for rel in referenced if (repo_root / rel).exists()]
    return present, referenced


def discover_all(
    repo_root: Path,
    jeveration_root: Path = DEFAULT_JEVERATION_ROOT,
    hub_root: Path = DEFAULT_HF_HUB_ROOT,
) -> DiscoveryReport:
    report = DiscoveryReport()
    jeveration = discover_jeveration(jeveration_root, hub_root)
    if jeveration is not None:
        report.entries.append(jeveration)
    else:
        report.notes.append(f"Jeveration not found at {jeveration_root}")
    qwen_vl = discover_qwen_vl(repo_root)
    if qwen_vl is not None:
        report.entries.append(qwen_vl)
    else:
        report.notes.append(f"Qwen2.5-VL not found at {DEFAULT_QWEN_VL_DIRNAME}")
    report.hub_models = discover_huggingface_hub(hub_root)
    if not report.hub_models:
        report.notes.append(f"No cached Hub repositories at {hub_root}")
    present, referenced = discover_research_tool_models(repo_root)
    for rel in present:
        report.notes.append(f"research-local present: {rel}")
    for rel in referenced:
        if rel not in present:
            report.notes.append(f"research-local absent: {rel}")
    return report
