"""ANIME-07: versioned production library (assets, recipes, knowledge).

Deliberately small: one JSON catalogue + typed accessors. No database, no
service. Assets are referenced by relative path + sha256; recipes are
parameterised templates materialised into canonical ShotManifests.
"""

from __future__ import annotations

import hashlib
import json
from enum import StrEnum
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field, model_validator

from .cinematic import (
    AppearanceConfig,
    CameraConfig,
    CharacterRef,
    Environment,
    LightingConfig,
    MotionRef,
    OutputConfig,
    PropAsset,
    ShotManifest,
    WorldBlock,
    WorldState,
)


class LibraryError(RuntimeError):
    pass


class AssetKind(StrEnum):
    CHARACTER = "character"
    MOTION = "motion"
    COSTUME = "costume"
    ENVIRONMENT = "environment"
    PROP = "prop"
    RIG = "rig"
    RECIPE = "recipe"
    KNOWLEDGE = "knowledge"


class AssetEntry(BaseModel):
    id: str = Field(min_length=1)
    version: str = Field(default="v1", min_length=1)
    kind: AssetKind
    path: str | None = None  # library-root-relative file (assets only)
    sha256: str | None = None
    inline: dict[str, Any] = Field(default_factory=dict)
    tags: list[str] = Field(default_factory=list)
    provenance: dict[str, Any] = Field(default_factory=dict)
    notes: str = ""

    @model_validator(mode="after")
    def _check(self) -> "AssetEntry":
        if self.kind not in {AssetKind.RECIPE, AssetKind.KNOWLEDGE}:
            if not self.path and not self.inline:
                raise ValueError(f"{self.kind} entry needs path or inline")
        if self.sha256 and self.sha256.startswith("sha256:"):
            raise ValueError("sha256 must be the bare hex digest")
        return self

    @property
    def ref(self) -> str:
        return f"{self.id}@{self.version}"


class KnowledgeEntry(BaseModel):
    id: str = Field(min_length=1)
    claim: str = Field(min_length=1)
    evidence: str = Field(min_length=1)
    tags: list[str] = Field(default_factory=list)
    confidence: float = Field(default=0.5, ge=0, le=1)
    stage: str = ""

    def applies_to(self, *tags: str) -> bool:
        return any(t in self.tags for t in tags)


class Recipe(BaseModel):
    id: str = Field(min_length=1)
    version: str = Field(default="v1", min_length=1)
    kind: str  # walk | interaction | closeup | detail
    matches: list[str] = Field(min_length=1)  # planner keywords
    template: dict[str, Any]
    requires: list[str] = Field(default_factory=list)  # slot names
    knowledge: list[str] = Field(default_factory=list)  # knowledge ids
    uses_character: bool = True
    provenance: dict[str, Any] = Field(default_factory=dict)


class Catalogue(BaseModel):
    schema_version: str = "0.1"
    root: str = "."  # library root, relative to the catalogue file
    entries: list[AssetEntry] = Field(default_factory=list)
    recipes: list[Recipe] = Field(default_factory=list)
    knowledge: list[KnowledgeEntry] = Field(default_factory=list)

    # -- lookup ----------------------------------------------------------
    def get(self, kind: AssetKind, asset_id: str,
            version: str | None = None) -> AssetEntry:
        matches = [e for e in self.entries
                   if e.kind == kind and e.id == asset_id
                   and (version is None or e.version == version)]
        if not matches:
            raise LibraryError(f"no {kind} entry {asset_id}"
                               + (f"@{version}" if version else ""))
        if version is None and len({m.version for m in matches}) > 1:
            newest = sorted(matches, key=lambda m: m.version)[-1]
            return newest
        return matches[0]

    def find(self, kind: AssetKind, *tags: str) -> list[AssetEntry]:
        return [e for e in self.entries
                if e.kind == kind and (not tags or any(t in e.tags for t in tags))]

    def knowledge_for(self, *tags: str) -> list[KnowledgeEntry]:
        return [k for k in self.knowledge if not tags or k.applies_to(*tags)]

    def recipe_for(self, intent: str) -> Recipe:
        low = intent.lower()
        best, best_score = None, 0
        for r in self.recipes:
            score = sum(1 for kw in r.matches if kw in low)
            if score > best_score:
                best, best_score = r, score
        if best is None:
            raise LibraryError(f"no recipe matches intent: {intent!r}")
        return best

    # -- integrity -------------------------------------------------------
    def verify(self, catalogue_path: Path) -> list[str]:
        problems = []
        root = (catalogue_path.parent / self.root).resolve()
        for e in self.entries:
            if not e.path:
                continue
            p = (root / e.path).resolve()
            if not p.exists():
                problems.append(f"missing {e.ref}: {p}")
                continue
            if e.sha256:
                digest = hashlib.sha256(p.read_bytes()).hexdigest()
                if digest != e.sha256:
                    problems.append(f"hash mismatch {e.ref}")
        ids = [e.ref for e in self.entries]
        if len(ids) != len(set(ids)):
            problems.append("duplicate asset refs")
        rids = [r.id for r in self.recipes]
        if len(rids) != len(set(rids)):
            problems.append("duplicate recipe ids")
        return problems


def load_catalogue(path: Path) -> Catalogue:
    try:
        return Catalogue.model_validate_json(path.read_text(encoding="utf-8"))
    except Exception as exc:
        raise LibraryError(f"invalid catalogue {path}: {exc}") from exc


def save_catalogue(cat: Catalogue, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(cat.model_dump_json(indent=2), encoding="utf-8")


def materialize(cat: Catalogue, recipe_id: str, *,
                scene_id: str, slots: dict[str, Any]) -> ShotManifest:
    """Fill a recipe template from catalogue assets + knowledge defaults.

    Slots: motion, costume, environment (ids). The template must produce a
    canonical ShotManifest; nothing renderer-specific is stored here.
    """
    recipes = [r for r in cat.recipes if r.id == recipe_id]
    if not recipes:
        raise LibraryError(f"unknown recipe {recipe_id}")
    recipe = recipes[0]
    missing = [s for s in recipe.requires if s not in slots]
    if missing:
        raise LibraryError(f"recipe {recipe_id} missing slots: {missing}")

    motion = cat.get(AssetKind.MOTION, slots["motion"])
    character = cat.get(AssetKind.CHARACTER, slots.get("character", "aria"))
    costume = slots.get("costume", "casual")
    env_entry = cat.get(AssetKind.ENVIRONMENT, slots["environment"])

    tpl = json.loads(json.dumps(recipe.template))
    world_ref = tpl.pop("world_ref", None)
    attachments = tpl.pop("attachments", None)
    reach = tpl.pop("reach", None)
    if isinstance(world_ref, str):
        world_ref = world_ref.format(**slots)
    if world_ref:
        env_id = world_ref.split("@")[0]
        werld = cat.get(AssetKind.ENVIRONMENT, env_id)
        if "world" not in werld.inline:
            raise LibraryError(f"environment {world_ref} has no world block")
        tpl["world"] = json.loads(json.dumps(werld.inline["world"]))
    if tpl.get("world") is not None and (attachments or reach):
        tpl["world"]["attachments"] = attachments or []
        tpl["world"]["reach"] = reach
    tpl.setdefault("id", f"shot-{scene_id}")
    tpl["id"] = tpl["id"].format(scene=scene_id)
    tpl.setdefault("scene_id", scene_id)
    tpl["scene_id"] = tpl["scene_id"].format(scene=scene_id)
    tpl.setdefault("metadata", {})
    tpl["metadata"] = {**tpl["metadata"],
                       "library": {"recipe": recipe.id,
                                   "knowledge": recipe.knowledge,
                                   "assets": [motion.ref, character.ref,
                                              env_entry.ref]}}

    # Knowledge-informed defaults: accepted camera ranges are injected only
    # when the template marks the value as "knowledge:<tag>".
    def fill(node: Any) -> Any:
        if isinstance(node, dict):
            return {k: fill(v) for k, v in node.items()}
        if isinstance(node, list):
            return [fill(v) for v in node]
        if isinstance(node, str) and node.startswith("knowledge:"):
            tag = node.split(":", 1)[1]
            entries = cat.knowledge_for(tag)
            if not entries:
                raise LibraryError(f"no knowledge for tag {tag!r}")
            return json.loads(entries[0].evidence) if entries[0].evidence.startswith(
                "{") else node
        return node

    tpl = fill(tpl)
    if recipe.uses_character:
        tpl["character"] = dict(character.inline["character"])
        tpl["motion"] = dict(motion.inline["motion"])
        tpl.setdefault("appearance", {})
        tpl["appearance"] = {"character_ref": tpl["character"]["id"] + "@"
                             + tpl["character"]["version"],
                             "costume": costume, "visible_accessories": []}
    else:
        tpl.pop("character", None)
        tpl.pop("motion", None)
        tpl.pop("appearance", None)
    tpl.setdefault("output", {"engine": "EEVEE", "fps": 24, "frames": 48,
                              "height": 360, "width": 640, "samples": 16})
    tpl.setdefault("lighting", {"preset": "day-soft", "sun_energy": 3.0,
                                "world_color": [0.62, 0.68, 0.78]})
    tpl.setdefault("camera", {"id": "cam-lib", "position": [0, -5, 1.8],
                              "look_at": [0, -0.35, 0.9], "lens_mm": 50.0,
                              "movement": "static", "movement_params": {}})
    return ShotManifest.model_validate(tpl)


def make_environment_from_catalogue(cat: Catalogue,
                                    env_ref: str) -> Environment:
    entry = cat.get(AssetKind.ENVIRONMENT, env_ref.split("@")[0],
                    env_ref.split("@")[1] if "@" in env_ref else None)
    return Environment.model_validate(entry.inline["environment"])
