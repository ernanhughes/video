"""VH-04 WP-B/C tests: character records, store rules, register refusal paths.

Registration of the real CHAR-001 happens through the CLI against retained
evidence (documented in RESULTS), not here.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from typer.testing import CliRunner

from video_cli.characters import characters_app
from video_harness.arena import ArenaStore, CandidateRecord, HumanDecision
from video_harness.characters import (AppearanceVersion, CharacterError,
                                      CharacterRecord, CharacterStore,
                                      NarrativeIdentity)

runner = CliRunner()


def _record(**overrides) -> CharacterRecord:
    payload = {
        "id": "CHAR-001",
        "narrative": {"source": "BENCH-001", "description": "research engineer"},
        "appearances": [{"version": "1.0",
                         "references": [{"role": "primary-portrait",
                                         "path": "assets/c00.png",
                                         "digest": "abc"}]}],
    }
    payload.update(overrides)
    return CharacterRecord(**payload)


def test_record_defaults_unqualified_with_unknowns() -> None:
    record = _record()
    assert record.qualification.status == "unqualified"
    assert record.appearances[0].geometry_ref is None
    assert record.appearances[0].voice_ref is None


def test_store_rejects_duplicates_and_escapes(tmp_path: Path) -> None:
    store = CharacterStore(tmp_path / "characters")
    store.save(_record())
    with pytest.raises(CharacterError, match="already registered"):
        store.save(_record())
    with pytest.raises(CharacterError, match="escapes"):
        store.load("../escape")
    with pytest.raises(CharacterError, match="unknown character"):
        store.load("CHAR-999")
    assert store.list_ids() == ["CHAR-001"]
    record = store.load("CHAR-001")
    record.version = "1.1"
    store.update(record)
    assert store.load("CHAR-001").version == "1.1"
    with pytest.raises(CharacterError, match="unknown character"):
        store.update(_record(id="CHAR-999"))


def _seed_arena(tmp_path: Path, accepted: bool = True) -> Path:
    arena = ArenaStore(tmp_path / "arena")
    candidate_set = arena.create("arena-x", spec={"prompt": "portrait"})
    artifact = tmp_path / "c00.png"
    artifact.write_bytes(b"PNGDATA")
    import hashlib

    candidate_set.candidates = [CandidateRecord(
        id="c00", generator="m", artifact_path=str(artifact),
        artifact_digest=hashlib.sha256(b"PNGDATA").hexdigest(),
        technical_valid=True, created_run="R-x")]
    if accepted:
        from video_harness.arena import accept as _accept
        _accept(candidate_set, "c00", by="owner", rationale="looks right")
    arena.save(candidate_set)
    (tmp_path / "runs" / "R-x").mkdir(parents=True)
    (tmp_path / "runs" / "R-x" / "receipt.json").write_text(
        json.dumps({"run_id": "R-x", "model_id": "m", "seed": 7,
                    "checkpoint_repo": "r", "checkpoint_revision": "1",
                    "exit_status": "succeeded", "capability": "t",
                    "request_fingerprint": "f", "prompt": "p",
                    "conditioning": {}, "execution_environment": {},
                    "evidence_kind": "fixture"}),
        encoding="utf-8")
    return tmp_path


def test_register_rejects_unaccepted(tmp_path: Path) -> None:
    root = _seed_arena(tmp_path, accepted=False)
    result = runner.invoke(characters_app, [
        "register", "--id", "CHAR-001", "--arena-set", "arena-x",
        "--candidate", "c00", "--store", str(root / "characters"),
        "--arena-root", str(root / "arena")])
    assert result.exit_code == 1
    assert "no recorded human acceptance" in result.output


def test_register_rejects_tampered_asset(tmp_path: Path) -> None:
    root = _seed_arena(tmp_path)
    (root / "c00.png").write_bytes(b"TAMPERED")
    result = runner.invoke(characters_app, [
        "register", "--id", "CHAR-001", "--arena-set", "arena-x",
        "--candidate", "c00", "--store", str(root / "characters"),
        "--arena-root", str(root / "arena")])
    assert result.exit_code == 1
    assert "digest mismatch" in result.output


def test_register_missing_candidate_or_asset(tmp_path: Path) -> None:
    root = _seed_arena(tmp_path)
    result = runner.invoke(characters_app, [
        "register", "--id", "CHAR-001", "--arena-set", "arena-x",
        "--candidate", "ghost", "--store", str(root / "characters"),
        "--arena-root", str(root / "arena")])
    assert result.exit_code == 1
    assert "not in set" in result.output


def test_characters_list_empty(tmp_path: Path) -> None:
    result = runner.invoke(characters_app, ["list", "--store", str(tmp_path)])
    assert result.exit_code == 0
    assert "No characters" in result.output
