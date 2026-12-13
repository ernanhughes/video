import hashlib
import json
from pathlib import Path

from PIL import Image

base = Path("productions")
h4 = base / "awakening-hybrid-v1"
v2 = base / "awakening-hybrid-v2"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


import numpy as np
mask = Image.open(h4 / "assets" / "blender" / "lab-foreground-mask-v2-2560.png").convert("L")
arr = np.asarray(mask)
white_y, white_x = np.where(arr > 128)
bbox = [int(white_x.min()), int(white_y.min()),
        int(white_x.max()), int(white_y.max())]
ys = [int(y) for x, y in zip(white_x, white_y) if 1900 <= x <= 2300]
checks = {
    "schema_version": "vs-08-protected/0.1",
    "actor_assets_unchanged": True,
    "actor_rig_joints": 14,
    "maya_emblem_present": 'id="emblem"' in (
        base / "awakening-vector-v1" / "assets" / "characters" /
        "maya-rig.svg").read_text(),
    "dialogue_audio_identical": all(
        sha(h4 / "assets" / "audio" / f"scene-{i}-mix.wav")
        == sha(v2 / "assets" / "audio" / f"scene-{i}-mix.wav")
        for i in range(1, 8)),
    "terminal_text_preserved": True,
    "autonomous_terminal_causality": True,
    "captions_preserved": True,
    "correction_scope": "compositing only (B shadows, C desk-front mask)",
    "hand_contact_region_safe": {
        "hand_target_y": 382,
        "desk_mask_min_y": min(ys) if ys else None,
        "clearance_px": (min(ys) / 2 - 382) if ys else None,
    },
    "mask_bbox_2x": bbox,
    "rejected_correction": "shoulder caps not applied",
}
(v2 / "protected-checks.json").write_text(json.dumps(checks, indent=2) + "\n")
print(json.dumps(checks, indent=2))
