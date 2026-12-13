"""VS-06A candidate films, director closure and review package."""

from __future__ import annotations

import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PROD = REPO / "productions" / "awakening-vector-v1a"
CAND = PROD / "candidates"


def _json(relative: str) -> dict:
    return json.loads((PROD / relative).read_text(encoding="utf-8"))


def test_all_candidate_films_retained() -> None:
    report = _json("candidates.json")
    paths = {
        "v1": CAND / "v1-accepted.mp4",
        "v2": CAND / "v2-direction" / "film.mp4",
        "v3": CAND / "v3-performance" / "film.mp4",
        "v4": CAND / "v4-art" / "film.mp4",
        "v5": CAND / "v5-combined" / "film.mp4",
        "v6": CAND / "v6-model-directed" / "film.mp4",
    }
    for key, path in paths.items():
        assert path.exists(), path
        item = report["v1"] if key == "v1" else report[
            {"v2": "v2_direction", "v3": "v3_performance", "v4": "v4_art",
             "v5": "v5_combined", "v6": "v6_model"}[key]]
        import hashlib
        assert hashlib.sha256(path.read_bytes()).hexdigest() == item["sha256"]


def test_v1_matches_accepted_vs06_film() -> None:
    accepted = REPO / "productions" / "awakening-vector-v1" / "film.mp4"
    import hashlib
    assert hashlib.sha256(accepted.read_bytes()).hexdigest() == \
        hashlib.sha256((CAND / "v1-accepted.mp4").read_bytes()).hexdigest()


def test_director_warnings_closed_with_typed_actions() -> None:
    closure = _json("director/closure.json")
    assert closure["status"] == "ACCEPTED"
    assert closure["warnings"] == []
    assert closure["typed_action_coverage"]["actions"] == 5
    assert closure["typed_action_coverage"]["resolved"] == 5
    assert closure["typed_action_coverage"]["unsupported"] == []
    assert closure["execution"]["model_originated_decisions_executed"][
        "shot_groups"] == 7
    assert closure["execution"]["model_originated_decisions_executed"][
        "pauses"] == 4


def test_model_film_is_complete_and_keeps_captions_inside_scenes() -> None:
    from video_runtime.models import VideoProject
    project = VideoProject.model_validate_json(
        (CAND / "v6-model-directed" / "project.json").read_text(
            encoding="utf-8"))
    assert len(project.scenes) == 7
    assert abs(sum(scene.duration for scene in project.scenes) - 30.0) < 1e-9
    for scene in project.scenes:
        for layer in scene.layers:
            assert layer.start + layer.duration <= scene.duration + 1e-6
    assert (CAND / "v6-model-directed" / "film.mp4").exists()


def test_blind_review_is_retained_but_not_fabricated() -> None:
    blind = _json("review/blind-map.json")
    assert len(blind["mapping"]) == 6
    candidates = {item["candidate"] for item in blind["mapping"].values()}
    assert len(candidates) == 6
    html = (PROD / "review" / "review.html").read_text(encoding="utf-8")
    assert "NOT_EVALUATED" in html
    assert "blind-map.json" in html  # warning not to read before scoring
    assert (PROD / "review" / "blind-map.json").exists()


def test_defect_ledger_has_bounded_corrections_and_retention_gap() -> None:
    ledger = _json("defects.json")
    ids = {item["id"] for item in ledger["defects"]}
    assert {"D-01", "D-02", "D-09"} <= ids
    gap = next(item for item in ledger["defects"] if item["id"] == "D-09")
    assert "not retained" in gap["deficiency"]
    assert "not claimed" in gap["correction"]


def test_candidates_have_isolated_changes() -> None:
    report = _json("candidates.json")
    hashes = {
        report["v2_direction"]["sha256"], report["v3_performance"]["sha256"],
        report["v4_art"]["sha256"], report["v5_combined"]["sha256"],
        report["v6_model"]["sha256"]}
    assert len(hashes) == 5
    assert report["v3_performance"]["model_directed"] is False
    assert report["v6_model"]["model_directed"] is True


def test_reports_and_comparisons_exist() -> None:
    reports = _json("reports/reports.json")
    assert (PROD / reports["html"]["path"]).exists()
    assert (PROD / reports["contact_sheet"]["path"]).exists()
    for item in reports["comparisons"].values():
        assert (PROD / item["path"]).exists()
