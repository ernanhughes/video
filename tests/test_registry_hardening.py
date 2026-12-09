"""VH-02 work package A: identity-bound qualification, checkpoint
verification, scope notes. Appended to the VH-01 registry suite."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from video_cli.models import models_app
from video_harness.discovery import discover_jeveration, discover_qwen_vl
from video_harness.registry import (
    CapabilityQualification,
    CheckpointRef,
    ModelEntry,
    ModelRegistry,
    QualificationStatus,
    RegistryError,
    entry_identity_fingerprint,
    load_registry,
    save_registry,
)
from test_model_registry import _entry, runner


def _qualified_entry(**overrides) -> ModelEntry:
    payload = {
        "adapter": "fixture_adapter",
        "adapter_version": "0.1",
        "qualification": "owner_demonstrated",
        "evidence_refs": ["smoke test 2026-12-09"],
    }
    payload.update(overrides)
    entry = _entry(**payload)
    entry.qualified_identity = entry.current_identity()
    return entry


def test_identity_fingerprint_stable_and_sensitive() -> None:
    entry = _qualified_entry()
    first = entry_identity_fingerprint(entry)
    assert entry_identity_fingerprint(entry) == first
    changed = entry.model_copy(
        update={"checkpoint": CheckpointRef(
            repo=entry.checkpoint.repo, revision=entry.checkpoint.revision,
            files=entry.checkpoint.files, digests={"weights.bin": "abc"})})
    assert entry_identity_fingerprint(changed) != first


def test_stale_on_checkpoint_digest_change() -> None:
    entry = _qualified_entry()
    assert entry.mark_stale_if_identity_changed() is False
    entry.checkpoint.digests = {"weights.bin": "deadbeef"}
    assert entry.mark_stale_if_identity_changed() is True
    assert entry.qualification_stale is True
    assert "checkpoint_digests" in entry.qualification_stale_reason
    assert entry.qualification == QualificationStatus.OWNER_DEMONSTRATED  # flag, not demotion


def test_stale_on_adapter_version_change() -> None:
    entry = _qualified_entry()
    entry.adapter_version = "0.2"
    assert entry.mark_stale_if_identity_changed() is True
    assert "adapter_version" in entry.qualification_stale_reason


def test_unqualified_entry_never_stale() -> None:
    entry = _entry()
    entry.adapter_version = "9.9"
    assert entry.mark_stale_if_identity_changed() is False
    assert entry.qualification_stale is False


def test_upsert_preserves_adapter_on_unqualified_refresh(tmp_path: Path) -> None:
    registry = ModelRegistry(models=[_entry(
        adapter="fixture_adapter", adapter_version="0.9",
        dependency_versions={"torch": "9.9"})])
    registry.upsert(_entry())  # discovery draft declares none of these
    refreshed = registry.get("fixture-model")
    assert refreshed.adapter == "fixture_adapter"
    assert refreshed.adapter_version == "0.9"
    assert refreshed.dependency_versions == {"torch": "9.9"}


def test_upsert_preserves_checkpoint_identity_evidence(tmp_path: Path) -> None:
    verified = _entry(
        adapter="fixture_adapter",
        checkpoint=CheckpointRef(files=["weights.bin"],
                                 digests={"weights.bin": "abc123"},
                                 verified_at="2026-12-09T00:00:00+00:00"),
    )
    registry = ModelRegistry(models=[verified])
    registry.upsert(_entry())  # discovery draft: no digests, no revision
    refreshed = registry.get("fixture-model")
    assert refreshed.checkpoint.digests == {"weights.bin": "abc123"}
    assert refreshed.checkpoint.verified_at == "2026-12-09T00:00:00+00:00"


def test_upsert_marks_stale_on_identity_move(tmp_path: Path) -> None:
    registry = ModelRegistry(models=[_qualified_entry()])
    draft = _entry(adapter="fixture_adapter", adapter_version="0.2",
                   evidence_refs=["smoke test"])
    registry.upsert(draft)
    refreshed = registry.get("fixture-model")
    assert refreshed.qualification == QualificationStatus.OWNER_DEMONSTRATED
    assert refreshed.qualification_stale is True


def test_capability_notes_must_be_declared() -> None:
    with pytest.raises(Exception, match="not a declared capability"):
        _entry(capability_notes={"video.teleport": "nope"})
    entry = _entry(capability_notes={"image.text_to_image": "512px only"})
    assert entry.capability_notes["image.text_to_image"] == "512px only"


def test_per_capability_qualification() -> None:
    entry = _qualified_entry(capability_qualification={
        "image.text_to_image": CapabilityQualification(
            status=QualificationStatus.OWNER_DEMONSTRATED,
            identity_fingerprint="abc123",
            evidence_refs=["smoke test"]),
    })
    qual = entry.capability_qualification["image.text_to_image"]
    assert qual.status == QualificationStatus.OWNER_DEMONSTRATED
    with pytest.raises(Exception, match="not a declared capability"):
        _entry(capability_qualification={
            "video.teleport": CapabilityQualification()})


def test_old_registry_loads_with_defaults(tmp_path: Path) -> None:
    path = tmp_path / "old.json"
    path.write_text(json.dumps({
        "schema_version": "0.1",
        "models": [{
            "schema_version": "0.1", "id": "legacy", "name": "Legacy",
            "family": "legacy", "capabilities": ["image.text_to_image"]}],
    }), encoding="utf-8")
    entry = load_registry(path).get("legacy")
    assert entry.qualification == QualificationStatus.UNQUALIFIED
    assert entry.qualified_identity is None
    assert entry.capability_qualification == {}
    assert load_registry(path).schema_version == "0.2"  # migrated on load
    path.write_text(json.dumps({"schema_version": "9.9", "models": []}), encoding="utf-8")
    with pytest.raises(RegistryError, match="not supported"):
        load_registry(path)


def test_discovery_records_no_digests(tmp_path: Path) -> None:
    install = tmp_path / "FakeGen"
    install.mkdir()
    for script in ("generate.py", "image_to_image.py", "dense_predict.py", "app.py"):
        (install / script).write_text("# fixture", encoding="utf-8")
    entry = discover_jeveration(install, tmp_path / "no-hub")
    assert entry is not None
    assert entry.checkpoint.digests == {}
    assert entry.checkpoint.revision is None  # unknown: no cached snapshots
    assert "vision.depth" in entry.capability_notes
    assert "indoor" in entry.capability_notes["vision.depth"]


def test_discovery_reads_hub_revision(tmp_path: Path) -> None:
    install = tmp_path / "FakeGen"
    install.mkdir()
    for script in ("generate.py", "image_to_image.py", "dense_predict.py", "app.py"):
        (install / script).write_text("# fixture", encoding="utf-8")
    hub = tmp_path / "hub" / "models--linlinlinlinsdada--Jeveration" / "snapshots"
    (hub / "revA").mkdir(parents=True)
    (hub / "revB").mkdir(parents=True)
    entry = discover_jeveration(install, tmp_path / "hub")
    assert entry is not None
    assert entry.checkpoint.revision == "revB"


def _verify_registry(tmp_path: Path, contents: bytes = b"fixture-weights") -> Path:
    path = tmp_path / "models.json"
    install = tmp_path / "install"
    install.mkdir()
    (install / "weights.bin").write_bytes(contents)
    save_registry(ModelRegistry(models=[_entry(
        installation=str(install),
        checkpoint=CheckpointRef(files=["weights.bin"]),
    )]), path)
    return path


def test_verify_records_digests_and_caches(tmp_path: Path) -> None:
    path = _verify_registry(tmp_path)
    cache = tmp_path / "digests.json"
    result = runner.invoke(models_app, [
        "verify", "fixture-model", "--registry", str(path),
        "--hub-root", str(tmp_path / "empty-hub"),
        "--digest-cache", str(cache)])
    assert result.exit_code == 0, result.output
    entry = load_registry(path).get("fixture-model")
    assert len(entry.checkpoint.digests["weights.bin"]) == 64
    assert entry.checkpoint.verified_at
    assert cache.exists()
    before = cache.read_bytes()
    result = runner.invoke(models_app, [
        "verify", "fixture-model", "--registry", str(path),
        "--hub-root", str(tmp_path / "empty-hub"),
        "--digest-cache", str(cache)])
    assert result.exit_code == 0, result.output
    assert "CACHED" in result.output  # second run reuses the cache, no rehash
    assert cache.read_bytes() == before


def test_verify_detects_changed_checkpoint(tmp_path: Path) -> None:
    path = _verify_registry(tmp_path)
    cache = tmp_path / "digests.json"
    args = ["verify", "fixture-model", "--registry", str(path),
            "--hub-root", str(tmp_path / "empty-hub"),
            "--digest-cache", str(cache)]
    assert runner.invoke(models_app, args).exit_code == 0
    digest_before = load_registry(path).get("fixture-model").checkpoint.digests["weights.bin"]
    (tmp_path / "install" / "weights.bin").write_bytes(b"tampered-weights!!")
    result = runner.invoke(models_app, args)
    assert result.exit_code == 2, result.output
    assert "CHANGED" in result.output
    digest_after = load_registry(path).get("fixture-model").checkpoint.digests["weights.bin"]
    assert digest_after != digest_before
    assert (entry_identity_fingerprint(load_registry(path).get("fixture-model"))
            != entry_identity_fingerprint(_entry()))


def test_verify_missing_file(tmp_path: Path) -> None:
    path = tmp_path / "models.json"
    install = tmp_path / "install"
    install.mkdir()
    save_registry(ModelRegistry(models=[_entry(
        installation=str(install),
        checkpoint=CheckpointRef(files=["absent.bin"]),
    )]), path)
    result = runner.invoke(models_app, [
        "verify", "fixture-model", "--registry", str(path),
        "--hub-root", str(tmp_path / "empty-hub"),
        "--digest-cache", str(tmp_path / "d.json")])
    assert result.exit_code == 2
    assert "MISSING" in result.output


def test_qualify_requires_evidence_and_binds_identity(tmp_path: Path) -> None:
    path = _verify_registry(tmp_path)
    result = runner.invoke(models_app, [
        "qualify", "fixture-model", "--registry", str(path),
        "--status", "owner_demonstrated"])
    assert result.exit_code == 1
    assert "evidence" in result.output.lower()
    result = runner.invoke(models_app, [
        "qualify", "fixture-model", "--registry", str(path),
        "--status", "owner_demonstrated",
        "--evidence", str(tmp_path / "ghost.txt")])
    assert result.exit_code == 1
    assert "does not exist" in result.output
    result = runner.invoke(models_app, [
        "qualify", "fixture-model", "--registry", str(path),
        "--status", "owner_demonstrated",
        "--evidence", "owner smoke test 2026-12-09"])
    assert result.exit_code == 0, result.output
    entry = load_registry(path).get("fixture-model")
    assert entry.qualification == QualificationStatus.OWNER_DEMONSTRATED
    assert entry.qualified_identity is not None
    assert entry.qualification_stale is False


def test_qualify_per_capability(tmp_path: Path) -> None:
    path = _verify_registry(tmp_path)
    result = runner.invoke(models_app, [
        "qualify", "fixture-model", "--registry", str(path),
        "--status", "owner_demonstrated",
        "--capability", "image.text_to_image",
        "--evidence", "smoke test"])
    assert result.exit_code == 0, result.output
    entry = load_registry(path).get("fixture-model")
    assert (entry.capability_qualification["image.text_to_image"].status
            == QualificationStatus.OWNER_DEMONSTRATED)
    result = runner.invoke(models_app, [
        "qualify", "fixture-model", "--registry", str(path),
        "--status", "owner_demonstrated",
        "--capability", "video.teleport",
        "--evidence", "smoke test"])
    assert result.exit_code == 1
    assert "not a declared capability" in result.output


def test_discover_qwen_vl_absent_and_present(tmp_path: Path) -> None:
    assert discover_qwen_vl(tmp_path / "repo") is None
    repo = tmp_path / "repo"
    install = repo / ".tools" / "anime05" / "models" / "Qwen2.5-VL-3B-Instruct"
    install.mkdir(parents=True)
    (install / "config.json").write_text("{}", encoding="utf-8")
    (install / "model-00001-of-00002.safetensors").write_bytes(b"w" * 64)
    entry = discover_qwen_vl(repo)
    assert entry is not None
    assert entry.id == "qwen-vl-local"
    assert entry.adapter is None  # declaration only
    assert entry.qualification == QualificationStatus.UNQUALIFIED
    assert [str(cap) for cap in entry.capabilities] == ["vision.semantic_evaluation"]
    assert entry.checkpoint.files == ["model-00001-of-00002.safetensors"]
    assert "research-local" in entry.evidence_refs[0]
