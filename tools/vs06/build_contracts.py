"""VS-06: canonical cinematic bindings for the Awakening production.

Uses existing CharacterRef, MotionRef, PoseTrack, ShotManifest, WorldBlock,
WorldState, AssetEntry and Catalogue contracts. The shot manifests are binding
and validation records; the actual frames are rendered by the vector/FFmpeg
path, recorded in metadata rather than misreported as Blender output.
"""

from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

from video_harness.performance_recipes import recipe_manifest
from video_harness.vector_actor import ActorRig, VectorPose
from video_runtime.cinematic import (Anchor, AnchorKind, AppearanceConfig,
                                     CameraConfig, CharacterRef, EnvInstance,
                                     Environment, MotionRef, OutputConfig,
                                     PoseTrack, PoseTrackFrame, PropAsset,
                                     Provenance, ShotManifest, WorldBlock,
                                     WorldState)
from video_runtime.library import (AssetEntry, AssetKind, Catalogue)

REPO = Path(__file__).resolve().parents[2]
PROD = REPO / "productions" / "awakening-vector-v1"
ASSETS = PROD / "assets"
CHAR = PROD / "characters"
MOTION = PROD / "motion"
SHOTS = PROD / "shots"
MANIFESTS = PROD / "shot-manifests"
WORLD_DIR = PROD / "world"
FPS = 30


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def character_ref(name: str) -> CharacterRef:
    payload = json.loads((CHAR / f"{name}.json").read_text(encoding="utf-8"))
    return CharacterRef(
        id=payload["id"], version=payload["version"], kind=payload["kind"],
        skeleton=payload["skeleton"], costumes=payload["costumes"],
        provenance=Provenance(
            source=payload["provenance"]["source"],
            license=payload["provenance"]["license"],
            authors=payload["provenance"].get("authors", ""),
            created=payload["provenance"].get("created", ""),
            asset_hash=payload["provenance"].get("asset_hash", ""),
            notes=f"voice={payload['voice']}; stage_scale={payload['stage_scale']}",
        ))


def motion_refs() -> dict[str, MotionRef]:
    skeleton = character_ref("maya").skeleton
    common = Provenance(
        source="VS-06 procedural vector motion", license="repo-generated",
        authors="Video Harness vector programme", created="2026-12-12",
        notes="2D cutout pose track; not extracted 3D motion")
    return {
        "idle": MotionRef(id="motion-idle", version="v1",
                          kind="procedural-idle", duration=4.0, fps=FPS,
                          target_skeleton=skeleton, root_motion="in_place",
                          provenance=common),
        "walk": MotionRef(id="motion-walk-contact", version="v1",
                          kind="procedural-contact-step", duration=4.0,
                          fps=FPS, target_skeleton=skeleton,
                          root_motion="traveling", provenance=common),
        "reach": MotionRef(id="motion-reach-ik", version="v1",
                           kind="procedural-ik-reach", duration=2.0, fps=FPS,
                           target_skeleton=skeleton, root_motion="in_place",
                           provenance=common),
        "reaction": MotionRef(id="motion-reaction-recipe", version="v1",
                              kind="procedural-recipe-overlay", duration=4.0,
                              fps=FPS, target_skeleton=skeleton,
                              root_motion="in_place", provenance=common),
        "listen": MotionRef(id="motion-listen-recipe", version="v1",
                            kind="procedural-recipe-overlay", duration=8.0,
                            fps=FPS, target_skeleton=skeleton,
                            root_motion="in_place", provenance=common),
    }


def build_world() -> WorldBlock:
    provenance = Provenance(
        source="VS-06 persistent Awakening laboratory",
        license="repo-generated", authors="Video Harness vector programme",
        created="2026-12-12")
    terminal = PropAsset(
        id="terminal", version="v1", kind="terminal",
        source_file="assets/terminal/terminal-idle.svg",
        anchors=[
            Anchor(id="screen", kind=AnchorKind.SURFACE,
                   position=[0.0, 0.0, 0.0], extent=[1.6, 0.9]),
            Anchor(id="control", kind=AnchorKind.GRASP,
                   position=[0.0, 0.1, 0.0]),
        ], provenance=provenance)
    doorway = PropAsset(
        id="doorway-east", version="v1", kind="doorway",
        source_file="assets/environment-lab.svg",
        anchors=[Anchor(id="hinge", kind=AnchorKind.HINGE,
                        position=[0.0, 0.0, 0.0], yaw=0.0)],
        provenance=provenance)
    tablet = PropAsset(
        id="service-tablet", version="v1", kind="tablet",
        source_file="assets/props/service-tablet.svg",
        anchors=[Anchor(id="grip", kind=AnchorKind.GRASP,
                        position=[0.0, 0.0, 0.0])],
        provenance=provenance)
    environment = Environment(
        id="awakening-lab", version="v1", bounds=[0, 0, 12.8, 7.2],
        instances=[
            EnvInstance(instance_id="terminal",
                        prop_ref="terminal@v1", position=[9.7, 0, 0]),
            EnvInstance(instance_id="doorway-east",
                        prop_ref="doorway-east@v1", position=[1.6, 0, 0]),
            EnvInstance(instance_id="service-tablet",
                        prop_ref="service-tablet@v1", position=[4.0, 0, 0]),
        ], provenance=provenance)
    state = WorldState(objects={
        "terminal": {"state": "idle", "surface": "desk", "holder": None},
        "doorway-east": {"state": "open"},
        "service-tablet": {"holder": "theo", "surface": None},
    })
    return WorldBlock(environment=environment,
                      props=[terminal, doorway, tablet],
                      state=state)


def camera(shot: dict) -> CameraConfig:
    movement = "push_in" if shot["id"] == "s7" else "static"
    return CameraConfig(
        id=f"camera-{shot['id']}", position=[6.4, 0.0, 10.0],
        look_at=[6.4, 0.0, 5.6], lens_mm=50.0, movement=movement,
        movement_params={"zoom": shot["zoom"], "center": shot["center"],
                         "projection_note": "2D crop/scale, not 3D rotation"},
        projection="orthographic", ortho_scale=12.8)


def pose_track() -> PoseTrack:
    rig = ActorRig.model_validate_json(
        (ASSETS / "characters" / "maya-rig.json").read_text(encoding="utf-8"))
    joints = [joint.id for joint in rig.joints]
    by_id = {joint.id: joint for joint in rig.joints}
    frames: list[PoseTrackFrame] = []
    for index in range(60):
        t = index / FPS
        pose = VectorPose(rotations={"head-joint": 1.5 * math.sin(t * 3),
                                     "torso-joint": 0.5 * math.sin(t * 2)})
        positions: dict[str, list[float]] = {}
        for joint in rig.joints:
            point = [joint.pivot[0], joint.pivot[1]]
            parent = joint.parent
            chain = []
            while parent:
                chain.append(by_id[parent])
                parent = by_id[parent].parent
            for ancestor in reversed(chain):
                angle = math.radians(pose.rotations.get(ancestor.id, 0.0))
                px, py = ancestor.pivot
                x, y = point
                point = [px + (x - px) * math.cos(angle)
                         - (y - py) * math.sin(angle),
                         py + (x - px) * math.sin(angle)
                         + (y - py) * math.cos(angle)]
            x = point[0] + pose.root[0]
            y = point[1] + pose.root[1]
            positions[joint.id] = [round(x, 3), round(y, 3), 0.0]
        frames.append(PoseTrackFrame(t=round(t, 3), joints=positions))
    return PoseTrack(
        id="pose-track-maya-idle", fps=FPS, joints=joints, frames=frames,
        provenance=Provenance(
            source="VS-06 rig validation idle", license="repo-generated",
            authors="Video Harness vector programme", created="2026-12-12",
            notes="contract validation track; not delivered performance"))


def main() -> int:
    for directory in (MOTION, MANIFESTS, WORLD_DIR, PROD / "catalogue"):
        directory.mkdir(parents=True, exist_ok=True)
    maya = character_ref("maya")
    theo = character_ref("theo")
    motions = motion_refs()
    for name, motion in motions.items():
        (MOTION / f"{name}.json").write_text(
            motion.model_dump_json(indent=2) + "\n", encoding="utf-8")
    world = build_world()
    (WORLD_DIR / "world.json").write_text(
        world.model_dump_json(indent=2) + "\n", encoding="utf-8")
    track = pose_track()
    (MOTION / "pose-track-maya-idle.json").write_text(
        track.model_dump_json(indent=2) + "\n", encoding="utf-8")

    shot_specs = json.loads((PROD / "manifest.json").read_text(
        encoding="utf-8"))["shots"]
    actor_by_shot = {
        "s1": ["maya"], "s2": ["maya", "theo"], "s3": ["maya", "theo"],
        "s4": ["maya", "theo"], "s5": [], "s6": ["maya", "theo"],
        "s7": ["maya", "theo"],
    }
    motion_by_shot = {"s1": "reach", "s2": "walk", "s3": "walk",
                      "s4": "listen", "s6": "reaction", "s7": "reaction"}
    manifests: list[str] = []
    for index, spec in enumerate(shot_specs):
        if not actor_by_shot[spec["id"]]:
            manifest = ShotManifest(
                id=f"{spec['id']}-insert", scene_id=spec["id"],
                duration=spec["duration"], camera=camera(spec),
                output=OutputConfig(width=1280, height=720, fps=FPS,
                                    frames=int(round(spec["duration"] * FPS)),
                                    flat=True),
                environment_id="awakening-lab@v1",
                metadata={"renderer": "vector-svg + FFmpeg",
                          "shot_name": spec["name"],
                          "composition": {"zoom": spec["zoom"],
                                          "center": spec["center"]},
                          "insert": "terminal close composition; no actor",
                          "world_state": "world/world.json"}, world=world)
            path = MANIFESTS / f"{spec['id']}-insert.json"
            path.write_text(manifest.model_dump_json(indent=2) + "\n",
                            encoding="utf-8")
            manifests.append(path.name)
            continue
        for actor_name in actor_by_shot[spec["id"]]:
            character = maya if actor_name == "maya" else theo
            manifest = ShotManifest(
                id=f"{spec['id']}-{actor_name}", scene_id=spec["id"],
                duration=spec["duration"], character=character,
                motion=motions[motion_by_shot.get(spec["id"], "idle")],
                appearance=AppearanceConfig(
                    character_ref=character.ref,
                    costume=character.costumes[0],
                    visible_accessories=(["service-tablet"]
                                         if actor_name == "theo" else [])),
                camera=camera(spec),
                output=OutputConfig(width=1280, height=720, fps=FPS,
                                    frames=int(round(spec["duration"] * FPS)),
                                    flat=True),
                environment_id="awakening-lab@v1",
                metadata={
                    "renderer": "vector-svg + FFmpeg",
                    "shot_name": spec["name"],
                    "composition": {"zoom": spec["zoom"],
                                    "center": spec["center"],
                                    "note": "2D crop/scale"},
                    "dialogue": [line["id"] for line in
                                 json.loads((PROD / "manifest.json").read_text(
                                     encoding="utf-8"))["dialogue"]
                                 if line["shot"] == spec["id"]],
                    "world_state": "world/world.json",
                }, world=world)
            path = MANIFESTS / f"{spec['id']}-{actor_name}.json"
            path.write_text(manifest.model_dump_json(indent=2) + "\n",
                            encoding="utf-8")
            manifests.append(path.name)

    catalogue = Catalogue(root=".", entries=[
        AssetEntry(id="maya", version="v1", kind=AssetKind.CHARACTER,
                   path="characters/maya.json", sha256=sha(CHAR / "maya.json"),
                   tags=["actor", "persistent"], provenance={"voice": "zira"}),
        AssetEntry(id="theo", version="v1", kind=AssetKind.CHARACTER,
                   path="characters/theo.json", sha256=sha(CHAR / "theo.json"),
                   tags=["actor", "persistent"], provenance={"voice": "david"}),
        AssetEntry(id="environment-lab", version="v1",
                   kind=AssetKind.ENVIRONMENT,
                   path="assets/environment-lab.svg",
                   sha256=sha(ASSETS / "environment-lab.svg"),
                   tags=["awakening-lab"]),
        AssetEntry(id="terminal", version="v1", kind=AssetKind.PROP,
                   path="assets/terminal/terminal-idle.svg",
                   sha256=sha(ASSETS / "terminal" / "terminal-idle.svg"),
                   tags=["terminal", "interaction"]),
        AssetEntry(id="service-tablet", version="v1", kind=AssetKind.PROP,
                   path="assets/props/service-tablet.svg",
                   sha256=sha(ASSETS / "props" / "service-tablet.svg"),
                   tags=["tablet", "held"]),
        *[AssetEntry(id=motion.id, version=motion.version,
                     kind=AssetKind.MOTION, path=f"motion/{name}.json",
                     sha256=sha(MOTION / f"{name}.json"),
                     tags=[motion.kind])
          for name, motion in motions.items()],
        AssetEntry(id="pose-track-maya-idle", version="v1",
                   kind=AssetKind.MOTION,
                   path="motion/pose-track-maya-idle.json",
                   sha256=sha(MOTION / "pose-track-maya-idle.json"),
                   tags=["pose-track", "validation"]),
        AssetEntry(id="vs06-recipes", version="0.1", kind=AssetKind.RECIPE,
                   inline=recipe_manifest(), tags=["performance"]),
    ])
    (PROD / "catalogue" / "catalogue.json").write_text(
        catalogue.model_dump_json(indent=2) + "\n", encoding="utf-8")
    report = {
        "schema_version": "vs-06-contracts/0.1",
        "characters": [maya.ref, theo.ref],
        "shot_manifests": manifests,
        "world": "world/world.json",
        "pose_track": {"path": "motion/pose-track-maya-idle.json",
                       "frames": len(track.frames), "joints": len(track.joints)},
        "catalogue": "catalogue/catalogue.json",
        "note": "ShotManifest is a binding/validation record; rendering is the "
                "vector-svg/FFmpeg path recorded in metadata, not Blender.",
    }
    (PROD / "contracts.json").write_text(json.dumps(report, indent=2) + "\n",
                                         encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
