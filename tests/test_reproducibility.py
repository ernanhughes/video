"""VH-08R: production reproducibility levels and dependency resolution."""

from __future__ import annotations

from pathlib import Path

import pytest

from video_harness.reproducibility import (Dependency, ProductionManifest,
                                           ReproducibilityLevel,
                                           assert_reproducible,
                                           check_reproducibility,
                                           fingerprint_file)


def _write(root: Path, rel: str, content: bytes = b"data") -> Path:
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(content)
    return p


def test_replay_ok_when_all_assets_present(tmp_path: Path) -> None:
    _write(tmp_path, "assets/hero.png")
    manifest = ProductionManifest(
        production_id="vh08-v2", level=ReproducibilityLevel.REPLAY,
        dependencies=[Dependency(path="assets/hero.png", kind="deterministic",
                                 digest=fingerprint_file(tmp_path / "assets/hero.png"))])
    report = check_reproducibility(tmp_path, manifest)
    assert report["verdict"] == "REPRODUCIBLE"
    assert report["replay_ok"] is True
    assert report["missing"] == []
    assert_reproducible(tmp_path, manifest)  # does not raise


def test_replay_fails_when_asset_missing(tmp_path: Path) -> None:
    manifest = ProductionManifest(
        production_id="vh08-v2", level=ReproducibilityLevel.REPLAY,
        dependencies=[Dependency(path="assets/shot-baseline.mp4",
                                 kind="deterministic", rebuildable=False)])
    report = check_reproducibility(tmp_path, manifest)
    assert report["verdict"] == "NOT_REPRODUCIBLE"
    assert "assets/shot-baseline.mp4" in report["missing"]
    with pytest.raises(ValueError, match="not reproducible"):
        assert_reproducible(tmp_path, manifest)


def test_rebuild_ok_when_missing_deterministic_asset_is_rebuildable(tmp_path: Path) -> None:
    # Deterministic asset missing but marked rebuildable -> PARTIAL (can be
    # rebuilt from committed sources on a clean checkout).
    manifest = ProductionManifest(
        production_id="vh08-v2", level=ReproducibilityLevel.REBUILD,
        dependencies=[Dependency(path="build/vh07/level1/shot-baseline.mp4",
                                 kind="deterministic", rebuildable=True)])
    report = check_reproducibility(tmp_path, manifest)
    assert report["verdict"] == "PARTIAL"
    assert report["missing"] == ["build/vh07/level1/shot-baseline.mp4"]
    assert report["rebuildable_missing"] == ["build/vh07/level1/shot-baseline.mp4"]
    assert_reproducible(tmp_path, manifest)  # rebuildable, so acceptable


def test_digest_mismatch_detected(tmp_path: Path) -> None:
    _write(tmp_path, "assets/hero.png", b"original")
    manifest = ProductionManifest(
        production_id="vh08-v2", level=ReproducibilityLevel.REPLAY,
        dependencies=[Dependency(path="assets/hero.png", kind="deterministic",
                                 digest="deadbeef")])
    report = check_reproducibility(tmp_path, manifest)
    assert report["verdict"] == "NOT_REPRODUCIBLE"
    assert "assets/hero.png" in report["digest_mismatch"]


def test_manifest_round_trip(tmp_path: Path) -> None:
    manifest = ProductionManifest(
        production_id="vh08-v2", level=ReproducibilityLevel.REBUILD,
        dependencies=[Dependency(path="a.png", kind="deterministic",
                                 digest="abc", rebuildable=True)],
        asset_fingerprints={"a.png": "abc"})
    text = manifest.to_json()
    restored = ProductionManifest.from_json(text)
    assert restored.production_id == "vh08-v2"
    assert restored.level == ReproducibilityLevel.REBUILD
    assert restored.dependencies[0].rebuildable is True
    assert restored.asset_fingerprints["a.png"] == "abc"
