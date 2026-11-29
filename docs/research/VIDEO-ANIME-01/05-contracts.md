# 05 — Asset and Scene Contract Proposals

**Status:** sketches for review. Not implemented. Naming follows the existing Pydantic style (`models.py`, `planning.py`). If adopted, these live in `src/video_runtime/cinematic.py` (new module) and validate independently of `VideoProject`.

## Design rules

1. Renderer-neutral: no `bpy`, UE, Remotion, or FFmpeg names in field semantics. Blender/UE specifics live in adapter configs, not here.
2. Reference by ID: `VideoProject` layers point at sidecar IDs + produced clip paths; sidecars never embed full `VideoProject`s.
3. Provenance mandatory: every asset records `source, license, license_url, authors, created_at, hash`. Unlicensed assets fail validation (mirror YT03 strict-label thinking).
4. Versioned: `id + version`. Shots pin asset versions. Costume/prop changes are new versions, not silent edits.

## Sketches

```python
class CharacterAsset(BaseModel):
    id: str; version: str = "v1"
    name: str
    appearance: dict[str, Any]  # face/hair/height/proportions refs + thumbnail paths
    rig: str  # rig_id (skeleton topology reference)
    costumes: list[str] = []   # costume_ids valid for this character
    expressions: list[str] = []  # happy/sad/angry/... morph or texture refs
    voice_id: str | None = None
    provenance: Provenance
    license: LicenseRef

class Rig(BaseModel):
    id: str; version: str = "v1"
    topology: str  # e.g. "humanoid-55" | "vrm-1.0" | custom
    joints: list[str]  # ordered joint names; hierarchy in edges
    edges: list[tuple[str, str]]
    rest_pose: dict[str, list[float]]  # joint -> quaternion/xyz
    limits: dict[str, dict[str, float]] = {}

class Costume(BaseModel):
    id: str; version: str = "v1"
    character_id: str
    meshes: list[str]  # asset paths (relative, project-rooted)
    physics: dict[str, Any] = {}

class MotionClip(BaseModel):
    id: str; version: str = "v1"
    kind: str  # walk | run | sit | stand | talk | dance | custom
    duration: float
    fps: float = 30.0
    source: str  # mixamo:<id> | mediapipe:<capture_id> | mocapanything:<run> | hand:<author>
    retarget_map: dict[str, str] = {}  # source joint -> rig joint
    loop: bool = False
    provenance: Provenance

class Environment(BaseModel):
    id: str; version: str = "v1"
    kind: str  # interior | street | nature | set
    location_id: str  # world-graph node (café-interior, etc.)
    assets: list[str] = []  # prop_ids placed
    lighting_rig: str | None = None
    provenance: Provenance

class Prop(BaseModel):
    id: str; version: str = "v1"
    name: str
    ownable: bool = True  # continuity-tracked if True
    provenance: Provenance

class CameraSpec(BaseModel):
    lens_mm: float = 35.0
    fov_deg: float | None = None
    position: list[float]  # xyz in set space
    look_at: list[float]
    movement: str = "static"  # static | dolly | orbit | handheld-ish params
    movement_params: dict[str, Any] = {}

class CinematicShot(BaseModel):
    id: str
    scene_id: str  # binds to a VideoProject scene
    start: float; duration: float
    method: str  # puppet2d | skeletal3d | generative | hybrid
    characters: list[str] = []  # character asset ids (with version pins in casting)
    casting: dict[str, str] = {}  # role -> character_id@version
    motions: dict[str, str] = {}  # character_id -> motion_id@version
    environment_id: str | None = None
    camera: CameraSpec
    continuity: dict[str, Any] = {}  # props in hand, costume, entrances/exits
    produced_clip: str | None = None  # renders/shots/<id>.mp4
    render_params: dict[str, Any] = {}  # adapter-level only (resolution, engine, seed)
```

## Validation to add (deterministic, no render needed)

- `unknown_asset`: shot references a character/motion/env version not in the library.
- `costume_continuity`: same character wears different costumes across shots in one scene without a change action.
- `prop_continuity`: ownable prop (book, cup) appears/disappears without acquire/release action.
- `presence_continuity`: character exits and speaks without re-entering.
- `motion_bounds`: motion duration vs shot duration mismatch without explicit retime.
- `license_block`: commercial-intended project references an asset whose license forbids it.
- `clip_missing`: shot has no produced clip at render time (warning in preview, error in finalize).

## Minimal ANIME-02 slice (not the full above)

Implement only: `CharacterAsset{id,name,rig,costumes,provenance}`, `MotionClip{id,kind,duration,source}`, `CinematicShot{id,scene_id,start,duration,method,characters,motions,camera,produced_clip}` + validators `unknown_asset` + `clip_missing`. Everything else stays in design docs until a shot needs it.
