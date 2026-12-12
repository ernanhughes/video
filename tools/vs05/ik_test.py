import json
from pathlib import Path

from video_harness.vector import render_svg
from video_harness.vector_actor import ActorRig, VectorPose, evaluate_pose, write_pose
from video_harness.vector_ik import solve_two_link

base = Path("examples/harness/vector-actor/v2/assets")
rig = ActorRig.model_validate_json((base / "rig-v2.json").read_text(encoding="utf-8"))
svg = (base / "engineer-rig-v2.svg").read_text(encoding="utf-8")
# Right arm: shoulder (316,192), upper rest (20,64), lower rest (12,62).
ik = solve_two_link((316, 192), (400, 285), 67.05, 63.15,
                    elbow_up=True, rest_upper_deg=72.65,
                    rest_lower_relative_deg=6.35,
                    upper_limits=(-120, 95), lower_limits=(-145, 0))
print(ik)
pose = VectorPose(rotations={
    "arm-right-upper": ik.upper_angle_deg or 0,
    "arm-right-fore": ik.lower_angle_deg or 0,
    "head-joint": 6,
}, gaze=[2.5, 1.5], expression="concerned")
write_pose(base / "ik-test.svg", evaluate_pose(svg, rig, pose))
render_svg(base / "ik-test.svg", base / "ik-test.png", size=(512, 512))
print("rendered")
