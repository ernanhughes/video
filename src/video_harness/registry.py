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


REGISTRY_SCHEMA_VERSION = "0.2"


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
    digests: dict[str, str] = Field(default_factory=dict)
    verified_at: str | None = None


class CapabilityQualification(BaseModel):
    """Per-capability qualification. The global `qualification` on an entry
    is the highest status achieved; this map records what was actually
    demonstrated, capability by capability, and against which identity."""

    status: QualificationStatus = QualificationStatus.UNQUALIFIED
    identity_fingerprint: str | None = None
    evidence_refs: list[str] = Field(default_factory=list)


def compute_identity_fingerprint(
    *,
    checkpoint_repo: str | None,
    checkpoint_revision: str | None,
    checkpoint_digests: dict[str, str],
    adapter: str | None,
    adapter_version: str | None,
    execution_mode: str | None,
    execution_device: str | None,
    execution_python: str | None,
    dependency_versions: dict[str, str],
) -> str:
    """Stable identity fingerprint. Unknown components are explicit nulls —
    a fingerprint with nulls is weaker, never silently stronger."""
    import hashlib
    import json

    canonical = {
        "adapter": adapter,
        "adapter_version": adapter_version,
        "checkpoint_digests": dict(sorted(checkpoint_digests.items())),
        "checkpoint_repo": checkpoint_repo,
        "checkpoint_revision": checkpoint_revision,
        "dependency_versions": dict(sorted(dependency_versions.items())),
        "execution_device": execution_device,
        "execution_mode": execution_mode,
        "execution_python": execution_python,
    }
    return hashlib.sha256(
        json.dumps(canonical, sort_keys=True).encode("utf-8")
    ).hexdigest()[:32]


def entry_identity_fingerprint(entry: "ModelEntry") -> str:
    return compute_identity_fingerprint(
        checkpoint_repo=entry.checkpoint.repo,
        checkpoint_revision=entry.checkpoint.revision,
        checkpoint_digests=entry.checkpoint.digests,
        adapter=entry.adapter,
        adapter_version=entry.adapter_version,
        execution_mode=entry.execution.mode,
        execution_device=entry.execution.device,
        execution_python=entry.execution.python,
        dependency_versions=entry.dependency_versions,
    )


def identity_diff(old: dict, new: dict) -> list[str]:
    """Name the top-level identity components that changed."""
    changed = []
    for key in sorted(set(old) | set(new)):
        if old.get(key) != new.get(key):
            changed.append(str(key))
    return changed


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
    adapter_version: str | None = None
    checkpoint: CheckpointRef = Field(default_factory=CheckpointRef)
    installation: str | None = None
    execution: ExecutionEnvironment = Field(default_factory=ExecutionEnvironment)
    dependency_versions: dict[str, str] = Field(default_factory=dict)
    capabilities: list[KnownCapability] = Field(min_length=1)
    capability_notes: dict[str, str] = Field(default_factory=dict)
    capability_qualification: dict[str, CapabilityQualification] = Field(default_factory=dict)
    inputs: list[str] = Field(default_factory=list)
    outputs: list[str] = Field(default_factory=list)
    supported_dimensions: list[list[int]] | None = None
    resources: ResourceRequirements = Field(default_factory=ResourceRequirements)
    license: LicenseInfo = Field(default_factory=LicenseInfo)
    availability: AvailabilityStatus = AvailabilityStatus.UNKNOWN
    qualification: QualificationStatus = QualificationStatus.UNQUALIFIED
    qualified_identity: dict | None = None
    qualification_stale: bool = False
    qualification_stale_reason: str = ""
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
        capability_values = {str(item.value) for item in self.capabilities}
        for key in (*self.capability_notes, *self.capability_qualification):
            if key not in capability_values:
                raise ValueError(
                    f"capability map key {key!r} is not a declared capability "
                    f"of model {self.id!r}"
                )
        return self

    @field_validator("adapter")
    @classmethod
    def _adapter_must_be_importable_name(cls, value: str | None) -> str | None:
        if value is None:
            return None
        import re

        if not re.fullmatch(r"[a-zA-Z_][a-zA-Z0-9_]*", value):
            raise ValueError(
                f"adapter {value!r} must be a valid module name "
                "(it is imported as video_models.<adapter>)"
            )
        return value

    def current_identity(self) -> dict:
        """Snapshot of the identity components qualification binds to."""
        return {
            "adapter": self.adapter,
            "adapter_version": self.adapter_version,
            "checkpoint_digests": dict(sorted(self.checkpoint.digests.items())),
            "checkpoint_repo": self.checkpoint.repo,
            "checkpoint_revision": self.checkpoint.revision,
            "dependency_versions": dict(sorted(self.dependency_versions.items())),
            "execution_device": self.execution.device,
            "execution_mode": self.execution.mode,
            "execution_python": self.execution.python,
        }

    def mark_stale_if_identity_changed(self) -> bool:
        """Mark qualification stale when identity moved. Returns True if
        the entry transitioned to stale on this call. Never downgrades the
        recorded status — stale is a flag, not a demotion."""
        if self.qualification == QualificationStatus.UNQUALIFIED:
            self.qualification_stale = False
            self.qualification_stale_reason = ""
            return False
        if not self.qualified_identity:
            return False  # bound before identity tracking; leave to qualify
        changed = identity_diff(self.qualified_identity, self.current_identity())
        if changed:
            self.qualification_stale = True
            self.qualification_stale_reason = (
                f"identity components changed since qualification: {changed}"
            )
            return True
        self.qualification_stale = False
        self.qualification_stale_reason = ""
        return False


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
        (or a qualification run) owns that ladder. If identity-relevant
        fields moved under a qualification, the entry is marked stale
        instead of silently carrying the old verdict forward.
        """
        for index, existing in enumerate(self.models):
            if existing.id == entry.id:
                update: dict = {}
                # Operator-owned fields survive a discovery refresh: a draft
                # that does not declare them must not wipe them.
                if entry.adapter is None and existing.adapter is not None:
                    update["adapter"] = existing.adapter
                if entry.adapter_version is None and existing.adapter_version is not None:
                    update["adapter_version"] = existing.adapter_version
                if not entry.dependency_versions and existing.dependency_versions:
                    update["dependency_versions"] = existing.dependency_versions
                # Checkpoint identity evidence (digests, verified_at, revision)
                # is recorded by `models verify`, never by discovery: a draft
                # that lacks it must not wipe it.
                merged_checkpoint = entry.checkpoint.model_copy(update={
                    "digests": (entry.checkpoint.digests
                                or existing.checkpoint.digests),
                    "verified_at": (entry.checkpoint.verified_at
                                     or existing.checkpoint.verified_at),
                    "revision": (entry.checkpoint.revision
                                 or existing.checkpoint.revision),
                })
                if merged_checkpoint != entry.checkpoint:
                    update["checkpoint"] = merged_checkpoint
                if existing.qualification != QualificationStatus.UNQUALIFIED:
                    update.update({
                        "qualification": existing.qualification,
                        "qualified_identity": existing.qualified_identity,
                        "evidence_refs": existing.evidence_refs or entry.evidence_refs,
                        "capability_qualification": existing.capability_qualification
                        or entry.capability_qualification,
                    })
                if update:
                    entry = entry.model_copy(update=update)
                entry.mark_stale_if_identity_changed()
                self.models[index] = entry
                return
        entry.mark_stale_if_identity_changed()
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
        reg = ModelRegistry.model_validate_json(path.read_text(encoding="utf-8"))
    except RegistryError:
        raise
    except Exception as exc:
        raise RegistryError(f"invalid registry {path}: {exc}") from exc
    if reg.schema_version not in ("0.1", REGISTRY_SCHEMA_VERSION):
        raise RegistryError(
            f"registry {path} schema {reg.schema_version!r} is not supported "
            f"by this harness (supports 0.1, {REGISTRY_SCHEMA_VERSION})"
        )
    if reg.schema_version != REGISTRY_SCHEMA_VERSION:
        reg = reg.model_copy(update={"schema_version": REGISTRY_SCHEMA_VERSION})
    return reg


def save_registry(registry: ModelRegistry, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    normalized = [
        model.model_copy(update={"schema_version": REGISTRY_SCHEMA_VERSION})
        for model in sorted(registry.models, key=lambda item: item.id)
    ]
    ordered = registry.model_copy(
        update={"schema_version": REGISTRY_SCHEMA_VERSION, "models": normalized}
    )
    path.write_text(ordered.model_dump_json(indent=2) + "\n", encoding="utf-8")
