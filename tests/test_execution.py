"""VH-08R: transactional output publication (publish_outputs).

All-or-nothing: validation happens before any move, partial publications
are rolled back, and an atomic completion marker marks finished sets.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from video_models.execution import (
    ExecutionError,
    PUBLISH_COMPLETE_MARKER,
    publication_complete,
    publish_outputs,
)


def _real_replace(src, dst):
    import os
    os.replace(src, dst)


def test_publish_outputs_all_or_none_writes_marker(tmp_path: Path) -> None:
    staging = tmp_path / "staging"
    outputs = tmp_path / "outputs"
    staging.mkdir()
    (staging / "a.txt").write_text("alpha")
    (staging / "b.txt").write_text("beta")
    published = publish_outputs(staging, outputs, ["a.txt", "b.txt"])
    assert [p.name for p in published] == ["a.txt", "b.txt"]
    assert (outputs / "a.txt").read_text() == "alpha"
    assert (outputs / "b.txt").read_text() == "beta"
    assert publication_complete(outputs)
    # Staging is emptied (files moved out).
    assert not (staging / "a.txt").exists()


def test_publish_missing_source_publishes_nothing(tmp_path: Path) -> None:
    staging = tmp_path / "staging"
    outputs = tmp_path / "outputs"
    staging.mkdir()
    (staging / "a.txt").write_text("alpha")
    with pytest.raises(ExecutionError, match="missing or empty"):
        publish_outputs(staging, outputs, ["a.txt", "ghost.txt"])
    # Nothing moved: outputs empty, no marker.
    assert not list(outputs.iterdir())
    assert not publication_complete(outputs)


def test_publish_empty_source_publishes_nothing(tmp_path: Path) -> None:
    staging = tmp_path / "staging"
    outputs = tmp_path / "outputs"
    staging.mkdir()
    (staging / "a.txt").write_text("")
    with pytest.raises(ExecutionError, match="missing or empty"):
        publish_outputs(staging, outputs, ["a.txt"])
    assert not publication_complete(outputs)


def test_publish_destination_escape_publishes_nothing(tmp_path: Path) -> None:
    staging = tmp_path / "staging"
    outputs = tmp_path / "outputs"
    staging.mkdir()
    (staging / "a.txt").write_text("alpha")
    # Source exists but its resolved destination escapes outputs_dir.
    (tmp_path / "escape.txt").write_text("evil")
    with pytest.raises(ExecutionError, match="escapes"):
        publish_outputs(staging, outputs, ["../escape.txt"])
    # Nothing published into outputs; no marker.
    assert not list(outputs.iterdir())
    assert not publication_complete(outputs)
    # The escape source is untouched (never moved).
    assert (tmp_path / "escape.txt").exists()


def test_publish_partial_move_rolls_back(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    import video_models.execution as execution

    staging = tmp_path / "staging"
    outputs = tmp_path / "outputs"
    staging.mkdir()
    (staging / "a.txt").write_text("alpha")
    (staging / "b.txt").write_text("beta")

    calls = {"n": 0}

    def failing_replace(src, dst):
        calls["n"] += 1
        if calls["n"] == 2:
            raise OSError("disk error on second move")
        _real_replace(src, dst)

    monkeypatch.setattr(execution.os, "replace", failing_replace)
    with pytest.raises(ExecutionError, match="rolled back"):
        publish_outputs(staging, outputs, ["a.txt", "b.txt"])
    # First file rolled back to staging; second was never moved; outputs
    # empty; no marker.
    assert (staging / "a.txt").exists()
    assert (staging / "b.txt").exists()
    assert not list(outputs.iterdir())
    assert not publication_complete(outputs)


def test_publish_marker_write_rolls_back(tmp_path: Path,
                                          monkeypatch: pytest.MonkeyPatch) -> None:
    import video_models.execution as execution

    staging = tmp_path / "staging"
    outputs = tmp_path / "outputs"
    staging.mkdir()
    (staging / "a.txt").write_text("alpha")

    real_replace = execution.os.replace

    def marker_fails(src, dst):
        return real_replace(src, dst)

    monkeypatch.setattr(execution.os, "replace", marker_fails)
    # Make the manifest write fail by monkeypatching Path.write_text for the
    # marker only.
    original_write_text = Path.write_text

    def failing_write_text(self, data, *args, **kwargs):
        if "publish.complete" in self.name:
            raise OSError("no space left on device")
        return original_write_text(self, data, *args, **kwargs)

    monkeypatch.setattr(Path, "write_text", failing_write_text)
    with pytest.raises(ExecutionError, match="rolled back"):
        publish_outputs(staging, outputs, ["a.txt"])
    # File rolled back to staging; no marker.
    assert (staging / "a.txt").exists()
    assert not publication_complete(outputs)


def test_publication_complete_false_before_publish(tmp_path: Path) -> None:
    outputs = tmp_path / "outputs"
    outputs.mkdir()
    assert not publication_complete(outputs)


def test_incomplete_publication_not_visible_to_consumer(tmp_path: Path) -> None:
    """An interruption that leaves some files but no marker is not consumable.

    This models a process killed after moving one of two files: the moved
    file exists on disk, but publication_complete() stays False and
    publication_manifest() is None, so consumers must reject the set.
    """
    from video_models.execution import publication_manifest

    outputs = tmp_path / "outputs"
    outputs.mkdir()
    (outputs / "a.txt").write_text("alpha")  # only the first file moved
    assert (outputs / "a.txt").exists()
    assert publication_complete(outputs) is False
    assert publication_manifest(outputs) is None


def test_completed_publication_manifest_lists_every_file(tmp_path: Path) -> None:
    from video_models.execution import publication_manifest

    staging = tmp_path / "staging"
    outputs = tmp_path / "outputs"
    staging.mkdir()
    (staging / "a.txt").write_text("alpha")
    (staging / "b.txt").write_text("beta")
    publish_outputs(staging, outputs, ["a.txt", "b.txt"])
    manifest = publication_manifest(outputs)
    assert manifest is not None
    assert manifest["count"] == 2
    assert sorted(Path(p).name for p in manifest["files"]) == ["a.txt", "b.txt"]
