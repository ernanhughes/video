"""Minimal cinematic sidecar contracts for VIDEO-ANIME-02.

Shot manifests reference versioned character/motion assets by ID and pin
camera, appearance, lighting, and output config. Blender remains an execution
backend: the .blend scene is never the canonical representation.

Nothing here imports Blender, Unreal, or renderer internals.
"""

from __future__ import annotations

import json
from enum import StrEnum
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, Field, model_validator


class CinematicError(RuntimeError):
    pass


class Provenance(BaseModel):
    source: str = Field(min_length=1)
    license: str = Field(min_length=1)
    license_url: str | None = None
    authors: str = ""
    created: str = ""  # YYYY-MM-DD
    asset_hash: str = ""  # sha256 of the source asset file, when applicable
    notes: str = ""


class CharacterRef(BaseModel):
    id: str = Field(min_length=1)
    version: str = Field(default="v1", min_length=1)
    kind: str = Field(default="procedural-anime-puppet")  # e.g. vrm:<file> | procedural-anime-puppet
    skeleton: list[str] = Field(min_length=1)  # ordered bone names
    costumes: list[str] = Field(default_factory=list)  # available costume ids
    provenance: Provenance

    @property
    def ref(self) -> str:
        return f"{self.id}@{self.version}"


class MotionRef(BaseModel):
    id: str = Field(min_length=1)
    version: str = Field(default="v1", min_length=1)
    kind: str = Field(default="procedural-walk")  # e.g. mixamo:<clip> | procedural-walk
    duration: float = Field(gt=0)
    fps: float = Field(default=24.0, gt=0)
    source_skeleton: list[str] = Field(default_factory=list)
    target_skeleton: list[str] = Field(default_factory=list)
    loop: bool = False
    root_motion: Literal["in_place", "traveling"] = "traveling"
    provenance: Provenance

    @property
    def ref(self) -> str:
        return f"{self.id}@{self.version}"


class CameraConfig(BaseModel):
    id: str = Field(min_length=1)
    position: list[float] = Field(min_length=3, max_length=3)
    look_at: list[float] = Field(min_length=3, max_length=3)
    lens_mm: float = Field(default=50.0, gt=0)
    movement: Literal["static", "push_in"] = "static"
    movement_params: dict[str, Any] = Field(default_factory=dict)
    projection: Literal["perspective", "orthographic"] = "perspective"  # ANIME-05 D
    ortho_scale: float = Field(default=3.0, gt=0)


class AppearanceConfig(BaseModel):
    character_ref: str  # "<id>@<version>"
    costume: str = Field(min_length=1)
    visible_accessories: list[str] = Field(default_factory=list)


class LightingConfig(BaseModel):
    preset: str = Field(default="day-soft")
    sun_energy: float = Field(default=3.0, gt=0)
    fill_energy: float = Field(default=120.0, ge=0)
    world_color: list[float] = Field(default_factory=lambda: [0.62, 0.68, 0.78])


class OutputConfig(BaseModel):
    width: int = Field(default=1280, gt=0)
    height: int = Field(default=720, gt=0)
    fps: float = Field(default=24.0, gt=0)
    frames: int = Field(default=48, gt=0)
    engine: Literal["EEVEE", "CYCLES"] = "EEVEE"
    samples: int = Field(default=16, gt=0)
    passes: list[str] = Field(default_factory=list)  # e.g. ["mask"] (ANIME-05 E03)
    flat: bool = False  # shadeless orthographic-style render (ANIME-05 D)


class ShotManifest(BaseModel):
    id: str = Field(min_length=1)
    scene_id: str = Field(min_length=1)  # binds to a VideoProject scene
    duration: float = Field(gt=0)
    character: CharacterRef | None = None
    motion: MotionRef | None = None
    appearance: AppearanceConfig | None = None
    camera: CameraConfig
    lighting: LightingConfig = Field(default_factory=LightingConfig)
    output: OutputConfig = Field(default_factory=OutputConfig)
    environment_id: str = "ground-plane-neutral@v1"
    metadata: dict[str, Any] = Field(default_factory=dict)
    world: "WorldBlock | None" = None  # ANIME-04: optional environment/props/state

    @model_validator(mode="after")
    def _check_refs(self) -> "ShotManifest":
        if self.appearance and self.character:
            want = self.character.ref
            if self.appearance.character_ref != want:
                raise ValueError(
                    f"appearance.character_ref {self.appearance.character_ref!r} "
                    f"does not match character {want!r}"
                )
            if self.appearance.costume not in self.character.costumes:
                raise ValueError(
                    f"costume {self.appearance.costume!r} not in character costumes "
                    f"{self.character.costumes}"
                )
        if self.motion and self.character:
            missing = [b for b in self.motion.target_skeleton if b not in self.character.skeleton]
            if missing:
                raise ValueError(f"motion targets bones missing on character: {missing}")
        return self


def load_manifest(path: Path) -> ShotManifest:
    try:
        return ShotManifest.model_validate_json(path.read_text(encoding="utf-8"))
    except Exception as exc:
        raise CinematicError(f"invalid shot manifest {path}: {exc}") from exc


def save_manifest(manifest: ShotManifest, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(manifest.model_dump_json(indent=2), encoding="utf-8")


def resolve_scope(manifest: ShotManifest, shot_id: str) -> ShotManifest:
    """Enforce shot-scoped mutation: only the named shot may be edited."""
    if manifest.id != shot_id:
        raise CinematicError(
            f"shot {shot_id!r} is outside the permitted scope ({manifest.id!r})"
        )
    return manifest


# ----------------------------------------------------------------------------
# ANIME-03: model-independent motion representation
# ----------------------------------------------------------------------------

class PoseTrackFrame(BaseModel):
    t: float
    present: bool = True
    joints: dict[str, list[float]] = Field(default_factory=dict)
    image: dict[str, list[float]] = Field(default_factory=dict)

    @model_validator(mode="after")
    def _check_dims(self) -> "PoseTrackFrame":
        for name, v in self.joints.items():
            if len(v) not in (3, 4):
                raise ValueError(f"joint {name!r} must have 3 or 4 components")
        for name, v in self.image.items():
            if len(v) not in (2, 3):
                raise ValueError(f"image joint {name!r} must have 2 or 3 components")
        return self


class PoseTrack(BaseModel):
    id: str = Field(min_length=1)
    schema_version: str = Field(default="pose_track/0.1", min_length=1)
    fps: float = Field(gt=0)
    joints: list[str] = Field(min_length=1)
    frames: list[PoseTrackFrame] = Field(min_length=1)
    provenance: Provenance

    @model_validator(mode="after")
    def _check_coverage(self) -> "PoseTrack":
        if not self.schema_version.startswith("pose_track/"):
            raise ValueError("not a pose_track asset")
        names = set(self.joints)
        for i, f in enumerate(self.frames):
            if f.present and set(f.joints) != names:
                raise ValueError(
                    f"frame {i} joints {sorted(f.joints)} != track joints")
        return self


class AriaAnimFrame(BaseModel):
    root: list[float] = Field(min_length=3, max_length=3)
    bones: dict[str, list[float]] = Field(min_length=1)

    @model_validator(mode="after")
    def _check_quats(self) -> "AriaAnimFrame":
        for name, q in self.bones.items():
            if len(q) != 4:
                raise ValueError(f"bone {name!r} quaternion must have 4 components")
            n = sum(c * c for c in q) ** 0.5
            if abs(n - 1.0) > 0.01:
                raise ValueError(f"bone {name!r} quaternion not unit (norm {n:.3f})")
        return self


class AriaAnim(BaseModel):
    id: str = Field(min_length=1)
    schema_version: str = Field(default="aria_anim/0.1", min_length=1)
    fps: float = Field(gt=0)
    frames: list[AriaAnimFrame] = Field(min_length=1)
    provenance: Provenance

    @model_validator(mode="after")
    def _check_schema(self) -> "AriaAnim":
        if not self.schema_version.startswith("aria_anim/"):
            raise ValueError("not an aria_anim asset")
        return self


# ----------------------------------------------------------------------------
# ANIME-04: persistent worlds, props, spatial semantics, object state
# ----------------------------------------------------------------------------

class AnchorKind(StrEnum):
    SURFACE = "surface"    # usable surface (table top, shelf)
    GRASP = "grasp"        # hand grasp point (cup handle, book spine)
    SIT = "sit"            # sitting position + facing
    HINGE = "hinge"        # door/drawer pivot + swing axis
    PLACEMENT = "placement"  # valid release spot (sill, coaster)


class Anchor(BaseModel):
    id: str = Field(min_length=1)
    kind: AnchorKind
    position: list[float] = Field(min_length=3, max_length=3)  # prop-local, meters
    yaw: float = 0.0  # facing/orientation about +Z, radians
    extent: list[float] = Field(default_factory=lambda: [0.0, 0.0])  # [w, d] for surfaces


class PropAsset(BaseModel):
    id: str = Field(min_length=1)
    version: str = Field(default="v1", min_length=1)
    kind: str = Field(default="prop")
    source_file: str | None = None  # third-party asset, project-relative
    fixture: str | None = None  # procedural fallback builder id, e.g. "fixture:cup"
    anchors: list[Anchor] = Field(default_factory=list)
    provenance: Provenance

    @model_validator(mode="after")
    def _check_source(self) -> "PropAsset":
        if not self.source_file and not self.fixture:
            raise ValueError("prop needs source_file or fixture")
        if self.source_file and self.fixture:
            raise ValueError("prop must use exactly one of source_file/fixture")
        ids = [a.id for a in self.anchors]
        if len(ids) != len(set(ids)):
            raise ValueError("duplicate anchor ids")
        return self

    @property
    def ref(self) -> str:
        return f"{self.id}@{self.version}"


class EnvInstance(BaseModel):
    instance_id: str = Field(min_length=1)
    prop_ref: str = Field(min_length=1)  # "<id>@<version>"
    position: list[float] = Field(min_length=3, max_length=3)  # world, meters
    yaw: float = 0.0
    scale: float = Field(default=1.0, gt=0)
    flat_color: list[float] | None = None  # optional material override (R7 rug test)


class Environment(BaseModel):
    id: str = Field(min_length=1)
    version: str = Field(default="v1", min_length=1)
    units: Literal["meters"] = "meters"
    floor_z: float = 0.0
    bounds: list[float] = Field(min_length=4, max_length=4)  # [minx, miny, maxx, maxy]
    instances: list[EnvInstance] = Field(default_factory=list)
    lighting: LightingConfig = Field(default_factory=LightingConfig)
    provenance: Provenance

    @model_validator(mode="after")
    def _check_instances(self) -> "Environment":
        ids = [i.instance_id for i in self.instances]
        if len(ids) != len(set(ids)):
            raise ValueError("duplicate instance ids")
        for inst in self.instances:
            for c in inst.position:
                if not (isinstance(c, (int, float)) and c == c and abs(c) != float("inf")):
                    raise ValueError(f"invalid transform on {inst.instance_id}")
        return self

    @property
    def ref(self) -> str:
        return f"{self.id}@{self.version}"


class Attachment(BaseModel):
    prop_instance: str = Field(min_length=1)
    bone: str = Field(min_length=1)  # e.g. "forearm.R" (wrist end grasps)
    attach_frame: int = Field(ge=1)
    release_frame: int | None = None
    release_position: list[float] | None = None  # world; required if released
    grasp_offset: list[float] | None = None  # hand-local [x,y,z]; canonical hold

    @model_validator(mode="after")
    def _check_release(self) -> "Attachment":
        if self.release_frame is not None:
            if self.release_frame <= self.attach_frame:
                raise ValueError("release must follow attach")
            if self.release_position is None or len(self.release_position) != 3:
                raise ValueError("release requires a world position")
        if self.grasp_offset is not None and len(self.grasp_offset) != 3:
            raise ValueError("grasp_offset must be [x,y,z]")
        return self


class ReachEvent(BaseModel):
    """Staged/procedural reach overlay. Explicitly NOT extracted motion."""
    arm: Literal["L", "R"] = "R"
    target: list[float] = Field(min_length=3, max_length=3)  # world aim point
    start_frame: int = Field(ge=1)
    hold_frame: int = Field(ge=1)
    return_frame: int = Field(ge=1)
    root_override: list[float] | None = None  # static root while interacting
    label: str = Field(default="STAGED-PROCEDURAL-REACH")

    @model_validator(mode="after")
    def _check_order(self) -> "ReachEvent":
        if not (self.start_frame <= self.hold_frame <= self.return_frame):
            raise ValueError("reach frames must be ordered start<=hold<=return")
        if "STAGED" not in self.label:
            raise ValueError("reach must carry an explicit STAGED label "
                            "(procedural reach is never extracted motion)")
        return self


class WorldState(BaseModel):
    """Narrative+spatial state of movable objects at a shot boundary."""
    objects: dict[str, dict] = Field(default_factory=dict)
    # each: {position: [x,y,z] | None while held, holder: str | None,
    #        surface: str | None, env_ref: str}

    def pickup(self, obj: str, by: str) -> "WorldState":
        st = self.objects.get(obj)
        if st is None:
            raise CinematicError(f"pickup of unknown object {obj!r}")
        if st.get("holder") is not None:
            raise CinematicError(f"{obj!r} already held by {st['holder']!r}")
        out = self.model_copy(deep=True)
        out.objects[obj] = {**st, "holder": by, "surface": None, "position": None}
        return out

    def release(self, obj: str, surface: str, position: list[float]) -> "WorldState":
        st = self.objects.get(obj)
        if st is None:
            raise CinematicError(f"release of unknown object {obj!r}")
        if st.get("holder") is None:
            raise CinematicError(f"release of {obj!r} without a prior attachment")
        out = self.model_copy(deep=True)
        out.objects[obj] = {"holder": None, "surface": surface, "position": list(position),
                            "env_ref": st.get("env_ref", "")}
        return out

    def check_teleport(self, other: "WorldState", max_jump: float = 0.05) -> None:
        for obj, st in self.objects.items():
            if obj not in other.objects:
                raise CinematicError(f"object {obj!r} missing after boundary")
            a, b = st, other.objects[obj]
            if a.get("holder") is None and b.get("holder") is None:
                pa, pb = a.get("position"), b.get("position")
                if pa and pb:
                    d = sum((x - y) ** 2 for x, y in zip(pa, pb)) ** 0.5
                    if d > max_jump:
                        raise CinematicError(
                            f"object {obj!r} jumped {d:.3f} m across a cut")


class WorldBlock(BaseModel):
    environment: Environment
    props: list[PropAsset] = Field(default_factory=list)
    state: WorldState = Field(default_factory=WorldState)
    attachments: list[Attachment] = Field(default_factory=list)
    reach: ReachEvent | None = None

    @model_validator(mode="after")
    def _check_world(self) -> "WorldBlock":
        known = {p.ref: p for p in self.props}
        for inst in self.environment.instances:
            if inst.prop_ref not in known and not inst.prop_ref.startswith("fixture:"):
                raise ValueError(f"instance {inst.instance_id} references unknown {inst.prop_ref}")
        anchor_ids = {f"{p.id}.{a.id}" for p in self.props for a in p.anchors}
        for att in self.attachments:
            if att.prop_instance not in {i.instance_id for i in self.environment.instances}:
                raise ValueError(f"attachment on unknown instance {att.prop_instance}")
        for obj in self.state.objects:
            if obj not in {i.instance_id for i in self.environment.instances}:
                raise ValueError(f"state tracks unknown object {obj}")
        # double-hold without shared-hold state
        holders: dict[str, str] = {}
        for obj, st in self.state.objects.items():
            h = st.get("holder")
            if h:
                if obj in holders and holders[obj] != h:
                    raise ValueError(f"{obj} held by two characters")
                holders[obj] = h
        _ = anchor_ids  # anchor-existence checks happen at build (Blender) time
        return self


def load_track(path: Path) -> PoseTrack:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        raise CinematicError(f"invalid pose track {path}: {exc}") from exc
    data = dict(data)
    data["schema_version"] = data.get("schema", "pose_track/0.1")
    if "fps" not in data and isinstance(data.get("source"), dict):
        data["fps"] = data["source"].get("fps")
    data.setdefault("provenance", {
        "source": data.get("source", {}).get("video", "unknown"),
        "license": "unknown - verify before use",
    })
    try:
        return PoseTrack.model_validate(data)
    except Exception as exc:
        raise CinematicError(f"invalid pose track {path}: {exc}") from exc


def load_anim(path: Path) -> AriaAnim:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        raise CinematicError(f"invalid animation asset {path}: {exc}") from exc
    data = dict(data)
    data["schema_version"] = data.get("schema", "aria_anim/0.1")
    data.setdefault("provenance", {"source": "unknown", "license": "unknown"})
    try:
        return AriaAnim.model_validate(data)
    except Exception as exc:
        raise CinematicError(f"invalid animation asset {path}: {exc}") from exc


# Resolve the ShotManifest.world forward reference (WorldBlock is defined later
# in this module; `from __future__ import annotations` keeps it lazy).
ShotManifest.model_rebuild()
