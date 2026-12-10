"""VH-06 WP-A: persistent visual component contract.

A component is a separately-identified visual feature with its own source
asset (digest-bound), coordinate system, anchors, placement constraints,
visibility/occlusion policy, and evaluation requirements. Components are
reused across shots without duplicating the canonical source; per-shot
PLACEMENT is recorded separately and never baked into the component.

The canonical emblem is the first component; terminal-screen and
uniform-button follow the same contract (WP-I).
"""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

from pydantic import BaseModel, Field


class ComponentError(RuntimeError):
    pass


class ComponentAnchor(BaseModel):
    id: str = Field(min_length=1)
    fx: float = Field(ge=0.0, le=1.0)
    fy: float = Field(ge=0.0, le=1.0)
    meaning: str = ""


class SourceAsset(BaseModel):
    path: str = Field(min_length=1)
    digest: str = Field(min_length=1)
    kind: str = ""  # e.g. "photographic-crop", "svg", "texture"


class VisualComponent(BaseModel):
    id: str = Field(min_length=1)  # e.g. "comp-emblem-v1"
    version: str = "1.0"
    category: str = Field(min_length=1)  # emblem|costume-detail|label|...
    character_ref: str | None = None
    source: SourceAsset | None = None
    coordinate_system: str = "fractional"
    anchors: list[ComponentAnchor] = Field(default_factory=list)
    placement_constraints: dict[str, str] = Field(default_factory=dict)
    visibility_constraints: dict[str, str] = Field(default_factory=dict)
    occlusion_policy: str = "skip_if_covered"
    appearance_requirements: dict[str, str] = Field(default_factory=dict)
    evaluation_requirements: dict[str, str] = Field(default_factory=dict)
    provenance: dict[str, str] = Field(default_factory=dict)
    created_at: str = ""


class ComponentStore:
    def __init__(self, root: Path):
        self.root = root
        self.root.mkdir(parents=True, exist_ok=True)

    def _path(self, component_id: str) -> Path:
        candidate = (self.root / f"{component_id}.json").resolve()
        if self.root.resolve() not in candidate.parents:
            raise ComponentError(f"component id escapes store: {component_id}")
        return candidate

    def save(self, component: VisualComponent) -> Path:
        if not component.created_at:
            component.created_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        path = self._path(component.id)
        if path.exists():
            raise ComponentError(f"component already registered: {component.id}")
        path.write_text(component.model_dump_json(indent=2) + "\n", encoding="utf-8")
        return path

    def load(self, component_id: str) -> VisualComponent:
        path = self._path(component_id)
        if not path.is_file():
            raise ComponentError(f"unknown component: {component_id}")
        return VisualComponent.model_validate_json(path.read_text(encoding="utf-8"))

    def list_ids(self) -> list[str]:
        return sorted(path.stem for path in self.root.glob("comp-*.json"))

    def update(self, component: VisualComponent) -> Path:
        path = self._path(component.id)
        if not path.is_file():
            raise ComponentError(f"unknown component: {component.id}")
        path.write_text(component.model_dump_json(indent=2) + "\n", encoding="utf-8")
        return path
