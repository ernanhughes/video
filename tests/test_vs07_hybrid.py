"""VS-07 hybrid scene, native camera, director and production tests."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from PIL import Image, ImageFilter, ImageStat
from video_runtime.models import VideoProject

REPO = Path(__file__).resolve().parents[1]
PROD = REPO / "productions" / "awakening-hybrid-v1"
CAND = PROD / "candidates"


def _json(relative: str) -> dict:
    return json.loads((PROD / relative).read_text(encoding="utf-8"))


def test_blender_passes_are_real_and_high_resolution() -> None:
    for name in ("lab-rgb-2560.png", "lab-depth-2560.png",
                 "lab-foreground-mask-2560.png"):
        path = PROD / "assets" / "blender" / name
        assert path.exists()
        with Image.open(path) as image:
            assert image.size == (2560, 1440)
    assert (PROD / "assets" / "blender" / "awakening-lab.blend").exists()


def test_native_render_has_more_edge_detail_than_raster_crop() -> None:
    def variance(name: str) -> float:
        image = Image.open(PROD / "reports" / name).convert("L")
        return ImageStat.Stat(image.filter(ImageFilter.FIND_EDGES)).var[0]
    assert variance("native-s4.png") > variance("raster-s4.png") * 1.3


def test_hybrid_candidates_and_complete_film_exist() -> None:
    manifest = _json("manifest.json")
    for item in ("h2_raster", "h3_blender"):
        path = PROD / manifest[item]["film"]
        assert path.exists()
        assert path.stat().st_size > 50_000
    assert (PROD / "film.mp4").exists()
    assert manifest["h4_complete"]["sha256"] == hashlib.sha256(
        (PROD / "film.mp4").read_bytes()).hexdigest()


def test_complete_film_project_and_media_validate() -> None:
    project = VideoProject.model_validate_json(
        (PROD / "project.json").read_text(encoding="utf-8"))
    assert len(project.scenes) == 7
    assert abs(sum(scene.duration for scene in project.scenes) - 30.0) < 1e-9
    for scene in project.scenes:
        for layer in scene.layers:
            if layer.source:
                assert (PROD / layer.source).exists(), layer.source
    manifest = _json("manifest.json")
    assert manifest["h4_complete"]["bytes"] > 1_000_000


def test_layer_and_camera_manifests_are_explicit() -> None:
    layers = _json("layers.json")
    assert layers["ordering"][0] == "blender_background"
    assert "foreground-door" in {item["id"] for item in layers["layers"]}
    assert any(item["kind"] == "depth-pass" for item in layers["layers"])
    camera = _json("camera.json")
    assert camera["native_stage"] == [2560, 1440]
    assert camera["shots"]["s4"]["plan"]
    assert camera["shots"]["s7"]["push_in"] == [1.0, 1.2]


def test_director_generalisation_accepts_and_rejects() -> None:
    report = _json("director/generalisation.json")
    assert report["accepted"] == 3
    assert report["rejected"] == 6
    for item in report["cases"]:
        if item["name"] == "conflicting timed actions":
            assert not item["accepted"]
        if item["expected"] == "accept":
            assert item["accepted"]
        else:
            assert not item["accepted"]


def test_blind_review_package_not_fabricated() -> None:
    blind = _json("review/blind-map.json")
    assert len(blind["mapping"]) == 4
    html = (PROD / "review" / "review.html").read_text(encoding="utf-8")
    assert "NOT_EVALUATED" in html
    assert (PROD / "review" / "review.html").exists()


def test_synthesis_experiment_is_not_overclaimed() -> None:
    manifest = _json("manifest.json")
    assert manifest["h5_synthesis"]["status"] == "NOT_EVALUATED"
    assert "no authorised" in manifest["h5_synthesis"]["reason"]
