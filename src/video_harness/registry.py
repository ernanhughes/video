"""VIDEO-HARNESS VH-01: versioned model capability registry.

A registry entry declares what a model *can do* without requiring the
harness to understand its internals. Registration is a declaration, not
a proof: availability (is it installed and checkable here?) and
qualification (what evidence backs the claim?) are separate fields, and
unknown information is represented explicitly as ``None`` — never
fabricated.

Status ladders (kept deliberately distinct):

- availability: unknown -> missing -> installed -> available
  (``available`` means a readiness check passed on this machine.)
- qualification: unqualified -> owner_demonstrated -> adapter_integrated
  -> independently_qualified -> production_approved
  (an installed model is NOT automatically qualified.)
"""

from __future__ import annotations

from enum import StrEnum
from pathlib import Path

from pydantic import BaseModel, Field, field_validator, model_validator

from .capabilities import KnownCapability, vocabulary


REGISTRY_SCHEMA_VERSION = "0.1"


class RegistryError(RuntimeError):
    pass


class AvailabilityStatus(StrEnum):
    UNKNOWN = "unknown"
    MISSING = "missing"
    INSTALLED = "installed"
    AVAILABLE = "available"


class QualificationStatus(StrEnum):
    UNQUALIFIED = "unqualified"
    OWNER_DEMONSTRATED = "owner_demonstrated"
    ADAPTER_INTEGRATED = "adapter_integrated"
    INDEPENDENTLY_QUALIFIED = "independently_qualified"
    PRODUCTION_APPROVED = "production_approved"


class CheckpointRef(BaseModel):
    repo: str | None = None
    revision: str | None = None
    files: list[str] = Field(default_factory=list)


class LicenseInfo(BaseModel):
    name: str | None = None
    url: str | None = None
    notes: str = ""


class ResourceRequirements(BaseModel):
    """Measured numbers only. Unknown means unknown: ``measured`` is False
    and numeric fields stay ``None`` instead of carrying estimates."""

    vram_gb: float | None = Field(default=None, gt=0)
    ram_gb: float | None = Field(default=None, gt=0)
    measured: bool = False
    notes: str = ""


class ExecutionEnvironment(BaseModel):
    mode: str | None = None  # e.g. "isolated_process"
    device: str | None = None  # e.g. "cuda", "cpu"
    exclusive_gpu: bool | None = None
    python: str | None = None  # interpreter path or version, if known


class ModelEntry(BaseModel):
    schema_version: str = REGISTRY_SCHEMA_VERSION
    id: str = Field(min_length=1)
    name: str = Field(min_length=1)
    family: str = Field(min_length=1)
    adapter: str | None = None
    checkpoint: CheckpointRef = Field(default_factory=CheckpointRef)
    installation: str | None = None
    execution: ExecutionEnvironment = Field(default_factory=ExecutionEnvironment)
    capabilities: list[KnownCapability] = Field(min_length=1)
    inputs: list[str] = Field(default_factory=list)
    outputs: list[str] = Field(default_factory=list)
    supported_dimensions: list[list[int]] | None = None
    resources: ResourceRequirements = Field(default_factory=ResourceRequirements)
    license: LicenseInfo = Field(default_factory=LicenseInfo)
    availability: AvailabilityStatus = AvailabilityStatus.UNKNOWN
    qualification: QualificationStatus = QualificationStatus.UNQUALIFIED
    evidence_refs: list[str] = Field(default_factory=list)
    notes: str = ""

    @field_validator("capabilities", mode="before")
    @classmethod
    def _reject_unknown_capabilities(cls, value: object) -> object:
        if not isinstance(value, list):
            return value
        unknown = [item for item in value if item not in set(KnownCapability)]
        if unknown:
            raise ValueError(
                f"unknown capabilities: {sorted(str(u) for u in unknown)}; "
                f"known vocabulary: {vocabulary()}"
            )
        return value

    @model_validator(mode="after")
    def _check_qualification_consistency(self) -> "ModelEntry":
        if self.qualification in {
            QualificationStatus.ADAPTER_INTEGRATED,
            QualificationStatus.INDEPENDENTLY_QUALIFIED,
            QualificationStatus.PRODUCTION_APPROVED,
        } and not self.adapter:
            raise ValueError(
                f"qualification {self.qualification.value!r} requires an "
                "adapter identifier; registration must not imply an "
                "executable adapter exists"
            )
        if self.qualification != QualificationStatus.UNQUALIFIED and not self.evidence_refs:
            raise ValueError(
                f"qualification {self.qualification.value!r} requires at "
                "least one evidence reference"
            )
        return self


class ModelRegistry(BaseModel):
    schema_version: str = REGISTRY_SCHEMA_VERSION
    models: list[ModelEntry] = Field(default_factory=list)

    @model_validator(mode="after")
    def _check_unique_ids(self) -> "ModelRegistry":
        ids = [model.id for model in self.models]
        if len(ids) != len(set(ids)):
            duplicates = sorted({item for item in ids if ids.count(item) > 1})
            raise ValueError(f"duplicate model identifiers: {duplicates}")
        return self

    def get(self, model_id: str) -> ModelEntry:
        for model in self.models:
            if model.id == model_id:
                return model
        known = sorted(model.id for model in self.models)
        raise RegistryError(f"unknown model {model_id!r}; registered: {known}")

    def upsert(self, entry: ModelEntry) -> None:
        """Add a new entry or refresh a discovered one.

        Refreshing updates availability, installation, checkpoint and
        evidence, but never downgrades an existing qualification: a human
        (or a qualification run) owns that ladder.
        """
        for index, existing in enumerate(self.models):
            if existing.id == entry.id:
                if existing.qualification != QualificationStatus.UNQUALIFIED:
                    entry = entry.model_copy(
                        update={
                            "qualification": existing.qualification,
                            "adapter": existing.adapter or entry.adapter,
                        }
                    )
                self.models[index] = entry
                return
        self.models.append(entry)


def default_registry_path(repo_root: Path) -> Path:
    return repo_root / "config" / "models.json"


def load_registry(path: Path) -> ModelRegistry:
    if not path.exists():
        raise RegistryError(
            f"registry not found: {path}; run "
            "`video models discover --apply` to create it"
        )
    try:
        return ModelRegistry.model_validate_json(path.read_text(encoding="utf-8"))
    except RegistryError:
        raise
    except Exception as exc:
        raise RegistryError(f"invalid registry {path}: {exc}") from exc


def save_registry(registry: ModelRegistry, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    ordered = registry.model_copy(
        update={"models": sorted(registry.models, key=lambda item: item.id)}
    )
    path.write_text(ordered.model_dump_json(indent=2) + "\n", encoding="utf-8")
