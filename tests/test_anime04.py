"""ANIME-04 tests: world contracts, state machine, continuity, artifacts, IK."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools" / "anime03"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools" / "anime04"))

import rig_math as M  # noqa: E402
from stance import fk_frame  # noqa: E402
from video_runtime.cinematic import (  # noqa: E402
    CinematicError,
    Environment,
    ReachEvent,
    WorldBlock,
    WorldState,
    load_manifest,
)

REPO = Path(__file__).resolve().parents[1]
MANI = REPO / "tools" / "anime04" / "manifests"
WORK = REPO / ".tools" / "anime04"
REST = REPO / "tools" / "anime03" / "aria_rest.json"


def _env(**kw):
    d = {"id": "t", "version": "v1", "bounds": [0, 0, 2, 2], "instances": [],
         "provenance": {"source": "t", "license": "CC0"}}
    d.update(kw)
    return d


def _prop(pid="cup", **kw):
    d = {"id": pid, "version": "v1", "fixture": "fixture:cup",
         "provenance": {"source": "t", "license": "owned"}}
    d.update(kw)
    return d


def _world(instances, props, state):
    return WorldBlock(environment=_env(instances=instances), props=props,
                      state=state)


def _inst(iid, pref="cup@v1", pos=None):
    return {"instance_id": iid, "prop_ref": pref,
            "position": pos or [0, 0, 0]}


# --- rig math additions ---

def test_slerp_endpoints_and_mid():
    p = [1, 0, 0, 0]
    q = [0, 1, 0, 0]
    assert M.slerp(p, q, 0.0) == pytest.approx(p)
    assert M.slerp(p, q, 1.0) == pytest.approx(q)
    m = M.slerp(p, q, 0.5)
    assert abs(sum(c * c for c in m) - 1.0) < 1e-9
    assert m[0] == pytest.approx(m[1])


def test_mat3_to_quat_identity_and_turn():
    q = M.mat3_to_quat([1, 0, 0, 0, 1, 0, 0, 0, 1])
    assert q == pytest.approx([1, 0, 0, 0])
    # 90 deg about Z: X -> Y
    q = M.mat3_to_quat([0, -1, 0, 1, 0, 0, 0, 0, 1])
    assert M.qapply(q, [1, 0, 0]) == pytest.approx([0, 1, 0])


def test_fk_neutral_matches_rest():
    rest = json.loads(REST.read_text())
    pose = fk_frame({}, rest, [0, 0, 0])
    assert pose["shin.L"]["tail"] == pytest.approx(rest["shin.L"]["tail"], abs=1e-4)
    assert pose["head"]["tail"][2] == pytest.approx(rest["head"]["tail"][2], abs=1e-4)


# --- state machine ---

def _s():
    return WorldState(objects={
        "cup-1": {"holder": None, "surface": "desk-1",
                  "position": [0, 0, 1], "env_ref": "cafe@v1"}})


def test_pickup_release_cycle():
    s2 = _s().pickup("cup-1", by="aria")
    assert s2.objects["cup-1"]["holder"] == "aria"
    s3 = s2.release("cup-1", "sill-1", [1, 2, 3])
    assert s3.objects["cup-1"] == {"holder": None, "surface": "sill-1",
                                   "position": [1, 2, 3], "env_ref": "cafe@v1"}


def test_double_pickup_rejected():
    s2 = _s().pickup("cup-1", by="aria")
    with pytest.raises(CinematicError, match="already held"):
        s2.pickup("cup-1", by="bob")


def test_release_without_attach_rejected():
    with pytest.raises(CinematicError, match="without a prior attachment"):
        _s().release("cup-1", "x", [0, 0, 0])


def test_unknown_object_rejected():
    with pytest.raises(CinematicError, match="unknown object"):
        _s().pickup("ghost", by="aria")


def test_teleport_detected_and_epsilon_passes():
    a = WorldState(objects={"c": {"holder": None, "surface": "t",
                                 "position": [0, 0, 0], "env_ref": "e"}})
    far = WorldState(objects={"c": {"holder": None, "surface": "t",
                                 "position": [9, 9, 9], "env_ref": "e"}})
    near = WorldState(objects={"c": {"holder": None, "surface": "t",
                                  "position": [0.01, 0, 0], "env_ref": "e"}})
    with pytest.raises(CinematicError, match="jumped"):
        a.check_teleport(far)
    a.check_teleport(near)
    held = WorldState(objects={"c": {"holder": "aria", "surface": None,
                                  "position": None, "env_ref": "e"}})
    held.check_teleport(a)  # held objects travel with the holder


def test_missing_object_at_boundary():
    with pytest.raises(CinematicError, match="missing after boundary"):
        _s().check_teleport(WorldState(objects={}))


# --- environment / world validators ---

def test_duplicate_instance_rejected():
    with pytest.raises(Exception, match="duplicate instance"):
        _world([_inst("a"), _inst("a")], [_prop("cup")],
             {"objects": {}})


def test_unknown_prop_ref_rejected():
    with pytest.raises(Exception, match="unknown"):
        _world([_inst("a", "nope@v1")], [_prop("cup")], {"objects": {}})


def test_env_version_mismatch_rejected():
    with pytest.raises(Exception, match="unknown"):
        _world([_inst("a", "cup@v2")], [_prop("cup")], {"objects": {}})


def test_state_unknown_object_rejected():
    with pytest.raises(Exception, match="unknown object"):
        _world([_inst("cup-1")], [_prop("cup")],
             {"objects": {"ghost": {"holder": None, "surface": "t",
                                    "position": [0, 0, 0], "env_ref": "e"}}})


def test_nan_transform_rejected():
    with pytest.raises(Exception, match="invalid transform"):
        _world([_inst("a", pos=[0, 0, float("nan")])], [_prop("cup")],
             {"objects": {}})


def test_missing_provenance_rejected():
    bad = _prop("cup")
    del bad["provenance"]
    with pytest.raises(Exception):
        _world([_inst("a")], [bad], {"objects": {}})


def test_attachment_release_rules():
    from video_runtime.cinematic import Attachment
    with pytest.raises(Exception, match="follow attach"):
        Attachment(prop_instance="x", bone="forearm.R", attach_frame=10,
               release_frame=5, release_position=[0, 0, 0])
    with pytest.raises(Exception, match="release requires"):
        Attachment(prop_instance="x", bone="forearm.R", attach_frame=10,
               release_frame=20)
    ok = Attachment(prop_instance="x", bone="forearm.R", attach_frame=10,
                    release_frame=20, release_position=[0, 0, 0])
    assert ok.release_frame == 20


def test_reach_requires_staged_label_and_order():
    with pytest.raises(Exception, match="STAGED"):
        ReachEvent(target=[0, 0, 1], start_frame=1, hold_frame=5,
                 return_frame=9, label="natural motion")
    with pytest.raises(Exception, match="ordered"):
        ReachEvent(target=[0, 0, 1], start_frame=9, hold_frame=5,
                 return_frame=9)
    ok = ReachEvent(target=[0, 0, 1], start_frame=1, hold_frame=5,
                    return_frame=9)
    assert "STAGED" in ok.label


# --- continuity chain from manifests ---

def test_continuity_chain_w1_w2_w3():
    m1 = load_manifest(MANI / "shot_w1_establish.json")
    m2 = load_manifest(MANI / "shot_w2_pickup.json")
    m3 = load_manifest(MANI / "shot_w3_release.json")
    assert m1.world and m2.world and m3.world
    e1 = WorldState(objects=m1.metadata["state_final"])
    s2 = WorldState(objects=m2.metadata["state_initial"])
    e1.check_teleport(s2)
    e2 = WorldState(objects=m2.metadata["state_final"])
    s3 = WorldState(objects=m3.metadata["state_initial"])
    e2.check_teleport(s3)
    for a, b in ((e1, s2), (e2, s3)):
        ha = {o: s.get("holder") for o, s in a.objects.items()}
        hb = {o: s.get("holder") for o, s in b.objects.items()}
        assert ha == hb


# --- rendered artifacts ---

def test_rendered_world_shots():
    expect = {"w1": 72, "w2": 96, "w3": 72, "w4": 96, "w5": 96}
    for work, frames in expect.items():
        rp = WORK / work / "run_report.json"
        if not rp.exists():
            pytest.skip(f"{work} not rendered")
        rep = json.loads(rp.read_text())
        assert rep["blender_returncode"] == 0, work
        assert rep["frames_rendered"] == frames, work


def test_ik_slide_improved_and_knee_sane():
    lk = json.loads((WORK / "stance_walk.L.json").read_text())
    rk = json.loads((WORK / "stance_walk.R.json").read_text())
    li = json.loads((WORK / "stance_ik.L.json").read_text())
    ri = json.loads((WORK / "stance_ik.R.json").read_text())
    assert li["mean_slide_m"] < lk["mean_slide_m"] / 5
    assert ri["mean_slide_m"] < rk["mean_slide_m"] / 5
    assert li["intervals"] and ri["intervals"]


def test_missing_asset_file_fails_fast():
    completed = subprocess.run(
        [sys.executable, str(REPO / "tools" / "anime02" / "run_shot.py"),
         "--manifest", str(MANI / "shot_w1_establish.json"),
         "--work", str(WORK / "bad_assets"),
         "--assets-root", str(WORK / "nope-assets")],
        capture_output=True, text=True, timeout=300,
        cwd=str(REPO),
    )
    assert completed.returncode != 0


def test_anime05_contract_additions():
    from video_runtime.cinematic import CameraConfig, OutputConfig
    o = OutputConfig(passes=["mask"], flat=True)
    assert o.passes == ["mask"] and o.flat is True
    assert OutputConfig().passes == [] and OutputConfig().flat is False
    c = CameraConfig(id="x", position=[0, 0, 0], look_at=[0, 0, 0],
                     projection="orthographic", ortho_scale=3.0)
    assert c.projection == "orthographic"
    assert CameraConfig(id="y", position=[0, 0, 0],
                        look_at=[0, 0, 0]).projection == "perspective"


def test_revision_manifests_validate():
    mani = REPO / "tools" / "anime05" / "manifests"
    expect = {
        "shot_b1r1_w1.json": 72, "shot_b1r1_w2.json": 96,
        "shot_b1r1_w3.json": 72, "shot_b1r2_w1.json": 72,
        "shot_b1r2_w2.json": 96, "shot_b1r2_w3.json": 72,
        "shot_b1r3_w1.json": 90, "shot_b1r3_w2.json": 120,
        "shot_b1r3_w3.json": 90, "shot_b1r4_book.json": 96,
        "shot_b1r6_neutral.json": 72, "shot_b1r7_bluerug.json": 72,
    }
    for name, frames in expect.items():
        p = mani / name
        if not p.exists():
            pytest.skip(f"{name} not generated")
        m = load_manifest(p)
        assert m.output.frames == frames, name
    r7 = load_manifest(mani / "shot_b1r7_bluerug.json")
    rugs = [i for i in r7.world.environment.instances
            if i.instance_id == "rug-1"]
    assert rugs and rugs[0].flat_color == [0.2, 0.3, 0.9]
