"""VH-04 WP-B/C: persistent character records.

A character is a persistent structured entity, not a generated image. The
record survives model changes, checkpoint swaps and asset regeneration:
it binds narrative identity, versioned appearance constraints, reference
assets (by digest, never by bare path), optional geometry/rig/motion/voice
slots, provenance and qualification. Unavailable properties are explicit
None, never invented.

Characters reference Arena acceptances but do not reinterpret them: a
human-accepted depiction is recorded as exactly that, not as proof of
identity.
"""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

from pydantic import BaseModel, Field


class CharacterError(RuntimeError):
    pass


class NarrativeIdentity(BaseModel):
    source: str = Field(min_length=1)
    description: str = ""
    role: str = ""


class ReferenceAsset(BaseModel):
    role: str = Field(min_length=1)  # e.g. "primary-portrait"
    path: str = Field(min_length=1)
    digest: str = Field(min_length=1)
    run_id: str = ""
    model_id: str = ""
    seed: int | None = None


class AppearanceVersion(BaseModel):
    version: str = Field(min_length=1)
    constraints: dict[str, str] = Field(default_factory=dict)
    references: list[ReferenceAsset] = Field(default_factory=list)
    costume: dict[str, str] = Field(default_factory=dict)
    geometry_ref: str | None = None
    rig_ref: str | None = None
    motion_refs: list[str] = Field(default_factory=list)
    voice_ref: str | None = None
    expression_refs: list[str] = Field(default_factory=list)


class CharacterQualification(BaseModel):
    status: str = "unqualified"
    evidence_refs: list[str] = Field(default_factory=list)
    note: str = ""


class CharacterRecord(BaseModel):
    id: str = Field(min_length=1)  # e.g. "CHAR-001"
    version: str = "1.0"
    narrative: NarrativeIdentity
    appearances: list[AppearanceVersion] = Field(min_length=1)
    provenance: dict[str, str] = Field(default_factory=dict)
    qualification: CharacterQualification = Field(default_factory=CharacterQualification)
    created_at: str = ""


class CharacterStore:
    def __init__(self, root: Path):
        self.root = root
        self.root.mkdir(parents=True, exist_ok=True)

    def _path(self, char_id: str) -> Path:
        candidate = (self.root / f"{char_id}.json").resolve()
        if self.root.resolve() not in candidate.parents:
            raise CharacterError(f"character id escapes store: {char_id}")
        return candidate

    def save(self, record: CharacterRecord) -> Path:
        if not record.created_at:
            record.created_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        path = self._path(record.id)
        if path.exists():
            raise CharacterError(f"character already registered: {record.id} "
                                 "(new appearance versions go inside the record)")
        path.write_text(record.model_dump_json(indent=2) + "\n", encoding="utf-8")
        return path

    def load(self, char_id: str) -> CharacterRecord:
        path = self._path(char_id)
        if not path.is_file():
            raise CharacterError(f"unknown character: {char_id}")
        return CharacterRecord.model_validate_json(path.read_text(encoding="utf-8"))

    def list_ids(self) -> list[str]:
        return sorted(path.stem for path in self.root.glob("CHAR-*.json"))

    def update(self, record: CharacterRecord) -> Path:
        path = self._path(record.id)
        if not path.is_file():
            raise CharacterError(f"unknown character: {record.id}")
        path.write_text(record.model_dump_json(indent=2) + "\n", encoding="utf-8")
        return path
