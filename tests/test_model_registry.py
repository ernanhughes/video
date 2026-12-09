"""VH-01 tests: model registry contracts, discovery, CLI, persistence.

Discovery tests use temporary fixture installations only. Nothing here
loads model weights, imports torch, or runs inference: discovery and
readiness checks are filesystem inspection, and any test that would need
a real model uses an absent path and asserts the NOT READY outcome.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from typer.testing import CliRunner

from video_cli.models import capabilities_app, models_app
from video_harness.capabilities import KnownCapability, describe, vocabulary
from video_harness.discovery import (
    discover_all,
    discover_huggingface_hub,
    discover_jeveration,
)
from video_harness.registry import (
    AvailabilityStatus,
    CheckpointRef,
    ExecutionEnvironment,
    ModelEntry,
    ModelRegistry,
    QualificationStatus,
    RegistryError,
    load_registry,
    save_registry,
)

runner = CliRunner()


def _entry(**overrides) -> ModelEntry:
    payload = {
        "id": "fixture-model",
        "name": "Fixture Model",
        "family": "fixture",
        "capabilities": ["image.text_to_image"],
    }
    payload.update(overrides)
    return ModelEntry.model_validate(payload)


def test_vocabulary_covers_contract_list() -> None:
    expected = {
        "image.text_to_image", "image.edge_to_image", "image.depth_to_image",
        "image.colorize", "image.style_transfer", "image.inpaint", "image.upscale",
        "vision.segmentation", "vision.depth", "vision.surface_normals",
        "vision.pose", "vision.semantic_evaluation",
        "video.text_to_video", "video.image_to_video",
        "video.conditioned_generation", "video.frame_interpolation",
        "audio.text_to_speech", "audio.sound_generation",
        "audio.music_generation", "audio.lip_sync",
        "reasoning.plan", "reasoning.diagnose",
        "reasoning.select", "reasoning.correct",
    }
    assert set(vocabulary()) == expected
    assert describe("image.text_to_image") != ""


def test_valid_entry_defaults_to_unknown_unqualified() -> None:
    entry = _entry()
    assert entry.availability == AvailabilityStatus.UNKNOWN
    assert entry.qualification == QualificationStatus.UNQUALIFIED
    assert entry.adapter is None
    assert entry.resources.measured is False


def test_unknown_capability_rejected_with_vocabulary() -> None:
    with pytest.raises(Exception, match="unknown capabilities"):
        _entry(capabilities=["image.teleport_to_image"])


def test_missing_required_fields_rejected() -> None:
    with pytest.raises(Exception):
        ModelEntry.model_validate({"name": "No Id", "family": "fixture"})
    with pytest.raises(Exception):
        _entry(capabilities=[])


def test_duplicate_model_ids_rejected() -> None:
    with pytest.raises(Exception, match="duplicate model identifiers"):
        ModelRegistry(models=[_entry(), _entry()])


def test_qualified_status_requires_adapter_and_evidence() -> None:
    with pytest.raises(Exception, match="requires an adapter"):
        _entry(qualification="adapter_integrated",
               evidence_refs=["bench run 1"])
    with pytest.raises(Exception, match="requires at least one evidence"):
        _entry(qualification="owner_demonstrated", adapter="fixture_adapter")
    with pytest.raises(Exception, match="valid module name"):
        _entry(adapter="not-a-module")
    ok_entry = _entry(qualification="owner_demonstrated",
                      adapter="fixture_adapter",
                      evidence_refs=["owner smoke test 2026-12-09"])
    assert ok_entry.qualification == QualificationStatus.OWNER_DEMONSTRATED


def test_availability_and_qualification_are_independent() -> None:
    entry = _entry(availability="available", qualification="unqualified")
    assert entry.availability == AvailabilityStatus.AVAILABLE
    assert entry.qualification == QualificationStatus.UNQUALIFIED


def test_registry_get_unknown_names_registered() -> None:
    registry = ModelRegistry(models=[_entry()])
    with pytest.raises(RegistryError, match="registered"):
        registry.get("ghost-model")


def test_upsert_never_downgrades_qualification(tmp_path: Path) -> None:
    registry = ModelRegistry(models=[
        _entry(qualification="owner_demonstrated", adapter="fixture_adapter",
               evidence_refs=["smoke test"])
    ])
    draft = _entry(availability="installed")  # fresh discovery draft
    registry.upsert(draft)
    assert registry.get("fixture-model").qualification == QualificationStatus.OWNER_DEMONSTRATED
    assert registry.get("fixture-model").availability == AvailabilityStatus.INSTALLED
    registry.upsert(_entry(id="second", availability="installed"))
    assert sorted(model.id for model in registry.models) == ["fixture-model", "second"]


def test_persistence_round_trip_and_stable_serialization(tmp_path: Path) -> None:
    path = tmp_path / "models.json"
    registry = ModelRegistry(models=[
        _entry(id="b-model", availability="installed"),
        _entry(id="a-model", availability="available"),
    ])
    save_registry(registry, path)
    first = path.read_bytes()
    save_registry(load_registry(path), path)
    assert path.read_bytes() == first  # stable: identical bytes on rewrite
    reloaded = load_registry(path)
    assert [model.id for model in reloaded.models] == ["a-model", "b-model"]
    assert reloaded.schema_version == "0.2"


def test_load_missing_registry_points_to_discover(tmp_path: Path) -> None:
    with pytest.raises(RegistryError, match="discover --apply"):
        load_registry(tmp_path / "absent.json")


def test_discover_absent_roots_without_inference(tmp_path: Path) -> None:
    report = discover_all(
        repo_root=tmp_path,
        jeveration_root=tmp_path / "no-jeveration",
        hub_root=tmp_path / "no-hub",
    )
    assert report.entries == []
    assert report.hub_models == []
    assert any("not found" in note for note in report.notes)
    assert "torch" not in __import__("sys").modules


def test_discover_jeveration_absent_returns_none(tmp_path: Path) -> None:
    assert discover_jeveration(tmp_path / "missing") is None


def test_discover_fixture_installation_is_read_only(tmp_path: Path) -> None:
    install = tmp_path / "FakeGen"
    install.mkdir()
    for script in ("generate.py", "image_to_image.py", "dense_predict.py", "app.py"):
        (install / script).write_text("# fixture", encoding="utf-8")
    (install / "LICENSE").write_text("Fixture License 1.0", encoding="utf-8")
    before = sorted(p.name for p in install.iterdir())
    entry = discover_jeveration(install)
    assert entry is not None
    assert entry.qualification == QualificationStatus.UNQUALIFIED
    assert entry.adapter is None  # declaration only: no adapter implied
    assert {str(cap) for cap in entry.capabilities} >= {
        "image.text_to_image", "vision.depth", "vision.surface_normals",
    }
    assert sorted(p.name for p in install.iterdir()) == before  # untouched
    assert not (tmp_path / "models.json").exists()  # no persistence side effect


def test_discover_hub_lists_revisions(tmp_path: Path) -> None:
    repo = tmp_path / "models--acme--widget"
    (repo / "snapshots" / "rev1").mkdir(parents=True)
    found = discover_huggingface_hub(tmp_path)
    assert [(h.repo_id, h.revisions) for h in found] == [("acme/widget", ["rev1"])]
    assert discover_huggingface_hub(tmp_path / "absent") == []


def _seed_registry(tmp_path: Path) -> Path:
    path = tmp_path / "models.json"
    install = tmp_path / "install"
    install.mkdir()
    (install / "weights.bin").write_text("fixture", encoding="utf-8")
    save_registry(ModelRegistry(models=[ModelEntry(
        id="ready-model",
        name="Ready Model",
        family="fixture",
        installation=str(install),
        execution=ExecutionEnvironment(python=str(install / "python.exe")),
        capabilities=[KnownCapability.IMAGE_TEXT_TO_IMAGE],
        checkpoint=CheckpointRef(files=["weights.bin"]),
        availability=AvailabilityStatus.INSTALLED,
    )]), path)
    return path


def _install_fake_adapter(monkeypatch: pytest.MonkeyPatch, name: str = "fake_adapter") -> None:
    import sys
    import types

    module = types.ModuleType(f"video_models.{name}")
    module.ADAPTER_VERSION = "0.test"
    monkeypatch.setitem(sys.modules, f"video_models.{name}", module)


def test_cli_check_ready_requires_all_dimensions(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    path = _seed_registry(tmp_path)
    (tmp_path / "install" / "python.exe").write_text("fixture", encoding="utf-8")
    _install_fake_adapter(monkeypatch)
    result = runner.invoke(models_app, ["check", "ready-model", "--registry", str(path)])
    assert result.exit_code == 2, result.output  # no adapter declared -> not inference-ready
    assert "NOT READY FOR INFERENCE" in result.output
    assert "adapter" in result.output
    result = runner.invoke(
        models_app, ["check", "ready-model", "--registry", str(path), "--json"])
    assert result.exit_code == 2, result.output
    payload = json.loads(result.output)
    assert payload["inference_ready"] is False
    assert set(payload["dimensions"]) == {
        "installation", "checkpoint", "adapter", "inference",
        "authorization", "qualification", "production",
    }


def test_cli_check_exit_zero_needs_executable_adapter(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    path = tmp_path / "models.json"
    install = tmp_path / "install"
    install.mkdir()
    (install / "weights.bin").write_text("fixture", encoding="utf-8")
    save_registry(ModelRegistry(models=[_entry(
        installation=str(install),
        adapter="fake_adapter",
        adapter_version="0.test",
        checkpoint=CheckpointRef(files=["weights.bin"]),
    )]), path)
    _install_fake_adapter(monkeypatch)
    result = runner.invoke(models_app, ["check", "fixture-model", "--registry", str(path)])
    assert result.exit_code == 0, result.output
    assert "READY FOR INFERENCE" in result.output


def test_cli_check_missing_installation_is_not_ready(tmp_path: Path) -> None:
    path = tmp_path / "models.json"
    save_registry(ModelRegistry(models=[_entry(
        installation=str(tmp_path / "gone"))]), path)
    result = runner.invoke(models_app, ["check", "fixture-model", "--registry", str(path)])
    assert result.exit_code == 2
    assert "NOT READY FOR INFERENCE" in result.output
    assert "installation not found" in result.output


def test_cli_check_missing_checkpoint_and_interpreter(tmp_path: Path) -> None:
    install = tmp_path / "install"
    install.mkdir()
    path = tmp_path / "models.json"
    save_registry(ModelRegistry(models=[_entry(
        installation=str(install),
        execution=ExecutionEnvironment(python=str(install / "missing-python.exe")),
        checkpoint=CheckpointRef(files=["no-such-checkpoint-12345.pt"]),
    )]), path)
    result = runner.invoke(models_app, [
        "check", "fixture-model", "--registry", str(path),
        "--hub-root", str(tmp_path / "empty-hub")])
    assert result.exit_code == 2
    assert "missing: ['no-such-checkpoint-12345.pt']" in result.output
    assert "missing interpreter dependency" in result.output


def test_cli_unknown_model_exit_codes(tmp_path: Path) -> None:
    path = _seed_registry(tmp_path)
    for command in (["inspect", "ghost"], ["check", "ghost"]):
        result = runner.invoke(models_app, [*command, "--registry", str(path)])
        assert result.exit_code == 1
        assert "unknown model" in result.output


def test_cli_list_and_capabilities_json(tmp_path: Path) -> None:
    path = _seed_registry(tmp_path)
    result = runner.invoke(models_app, ["list", "--registry", str(path), "--json"])
    assert result.exit_code == 0, result.output
    payload = json.loads(result.output)
    assert payload["schema_version"] == "0.2"
    assert [m["id"] for m in payload["models"]] == ["ready-model"]
    result = runner.invoke(capabilities_app, ["--json"])
    assert result.exit_code == 0, result.output
    assert "image.text_to_image" in result.output
    # Single-command app: invoked without a command token. (Under the real
    # CLI it is reachable as `video capabilities list`.)


def test_cli_discover_is_read_only_by_default(tmp_path: Path) -> None:
    registry_path = tmp_path / "models.json"
    result = runner.invoke(models_app, [
        "discover", "--registry", str(registry_path),
        "--jeveration-root", str(tmp_path / "nothing"),
        "--hub-root", str(tmp_path / "nothing-hub")])
    assert result.exit_code == 0, result.output
    assert "Read-only" in result.output
    assert not registry_path.exists()
