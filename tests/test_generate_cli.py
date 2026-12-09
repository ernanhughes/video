"""VH-02 CLI tests: generate/runs refusal paths and receipt inspection.

No inference: every test either omits authorization, uses unknown
names/tasks, or operates on fixture receipts. Real generation is covered
by the JEV experiments and their retained receipts, not here.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from typer.testing import CliRunner

from video_cli.generate import generate_app, runs_app
from video_models.receipts import ExecutionReceipt, ReceiptStore

runner = CliRunner()


def test_generate_requires_authorize_flag(tmp_path: Path) -> None:
    result = runner.invoke(generate_app, [
        "image", "--model", "jeveration-local", "--prompt", "x",
        "--runs-root", str(tmp_path)])
    assert result.exit_code == 2
    assert "--authorize" in result.output


def test_generate_requires_gate_env(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("VIDEO_ALLOW_GENERATIVE", raising=False)
    result = runner.invoke(generate_app, [
        "image", "--model", "jeveration-local", "--prompt", "x",
        "--authorize", "--runs-root", str(tmp_path)])
    assert result.exit_code == 2
    assert "VIDEO_ALLOW_GENERATIVE" in result.output


def test_generate_unknown_model(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("VIDEO_ALLOW_GENERATIVE", "1")
    registry = tmp_path / "models.json"
    registry.write_text('{"schema_version": "0.2", "models": []}', encoding="utf-8")
    result = runner.invoke(generate_app, [
        "image", "--model", "ghost", "--prompt", "x",
        "--authorize", "--registry", str(registry),
        "--runs-root", str(tmp_path)])
    assert result.exit_code == 1
    assert "unknown model" in result.output


def test_generate_missing_input_fails_fast(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("VIDEO_ALLOW_GENERATIVE", "1")
    result = runner.invoke(generate_app, [
        "image", "--model", "jeveration-local", "--prompt", "x",
        "--task", "hed", "--input", str(tmp_path / "ghost.png"),
        "--authorize", "--runs-root", str(tmp_path)])
    assert result.exit_code == 1
    assert "input image not found" in result.output


def test_generate_unknown_task_rejected_before_inference(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("VIDEO_ALLOW_GENERATIVE", "1")
    result = runner.invoke(generate_app, [
        "image", "--model", "jeveration-local", "--prompt", "x",
        "--task", "teleport", "--authorize",
        "--runs-root", str(tmp_path)])
    assert result.exit_code == 1
    assert "unknown task" in result.output


def test_dense_unknown_tasks_rejected(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("VIDEO_ALLOW_GENERATIVE", "1")
    result = runner.invoke(generate_app, [
        "dense", "--model", "jeveration-local", "--image", "x.png",
        "--tasks", "teleport", "--authorize",
        "--runs-root", str(tmp_path)])
    assert result.exit_code == 1
    assert "unknown dense tasks" in result.output


def _seed_runs(tmp_path: Path) -> Path:
    store = ReceiptStore(tmp_path)
    store.save(ExecutionReceipt(run_id="R-a", exit_status="succeeded",
                                capability="image.text_to_image", wall_s=12.5,
                                evidence_kind="fixture"))
    store.save(ExecutionReceipt(run_id="R-b", exit_status="failed",
                                error="fixture boom", evidence_kind="fixture"))
    return tmp_path


def test_runs_list_and_inspect(tmp_path: Path) -> None:
    root = _seed_runs(tmp_path / "runs")
    result = runner.invoke(runs_app, ["list", "--runs-root", str(root)])
    assert result.exit_code == 0, result.output
    assert "R-a" in result.output and "R-b" in result.output
    result = runner.invoke(runs_app, ["inspect", "R-a", "--runs-root", str(root)])
    assert result.exit_code == 0, result.output
    assert "succeeded" in result.output
    result = runner.invoke(runs_app, ["inspect", "R-a", "--runs-root", str(root), "--json"])
    assert result.exit_code == 0, result.output
    assert json.loads(result.output)["run_id"] == "R-a"
    result = runner.invoke(runs_app, ["inspect", "R-ghost", "--runs-root", str(root)])
    assert result.exit_code == 1


def test_runs_list_empty(tmp_path: Path) -> None:
    result = runner.invoke(runs_app, ["list", "--runs-root", str(tmp_path / "empty")])
    assert result.exit_code == 0
    assert "No runs recorded" in result.output


def test_benchmark_corpus_valid() -> None:
    from pathlib import Path as _Path

    corpus_path = _Path(__file__).resolve().parents[1] / "benchmarks" / "visual" / "v0.1" / "cases.json"
    corpus = json.loads(corpus_path.read_text(encoding="utf-8"))
    assert corpus["version"] == "v0.1"
    ids = [case["id"] for case in corpus["cases"]]
    assert ids == ["BENCH-001", "BENCH-002", "BENCH-003", "BENCH-004"]
    for case in corpus["cases"]:
        for key in ("prompt", "required", "prohibited", "composition", "evaluation_rubric"):
            assert case[key], f"{case['id']} missing {key}"


def _seed_assess_run(tmp_path: Path, name: str = "R-img") -> Path:
    import cv2
    import numpy as np

    root = tmp_path / "runs"
    run_dir = root / name
    (run_dir / "outputs").mkdir(parents=True)
    image = (np.random.default_rng(7).integers(0, 256, size=(64, 64, 3))).astype("uint8")
    out = run_dir / "outputs" / "gen.png"
    assert cv2.imwrite(str(out), image)
    from video_models.receipts import sha256_file
    store = ReceiptStore(root)
    store.save(ExecutionReceipt(
        run_id=name, exit_status="succeeded", capability="image.text_to_image",
        requested_dimensions=[64, 64], output_paths=[str(out)],
        output_digests={"gen.png": sha256_file(out)}, evidence_kind="fixture"))
    return root


def test_runs_assess_pass(tmp_path: Path) -> None:
    root = _seed_assess_run(tmp_path)
    result = runner.invoke(runs_app, ["assess", "R-img", "--runs-root", str(root)])
    assert result.exit_code == 0, result.output
    assert "PASS" in result.output
    assert "decodable=PASS" in result.output
    assert "dimensions_match=PASS" in result.output
    assert "digest_match=PASS" in result.output


def test_runs_assess_blank_and_tamper(tmp_path: Path) -> None:
    import cv2
    import numpy as np

    root = _seed_assess_run(tmp_path)
    out = root / "R-img" / "outputs" / "gen.png"
    cv2.imwrite(str(out), np.zeros((64, 64, 3), dtype="uint8"))  # blank + digest mismatch
    result = runner.invoke(runs_app, ["assess", "R-img", "--runs-root", str(root), "--json"])
    assert result.exit_code == 2, result.output
    payload = json.loads(result.output)
    checks = payload["findings"][0]["checks"]
    assert checks["non_blank"] == "FAIL"
    assert checks["digest_match"] == "FAIL"


def test_runs_assess_npy_nan(tmp_path: Path) -> None:
    import numpy as np

    root = tmp_path / "runs"
    run_dir = root / "R-npy"
    (run_dir / "outputs").mkdir(parents=True)
    array = np.ones((4, 4), dtype="float32")
    array[0, 0] = float("nan")
    np.save(str(run_dir / "outputs" / "depth.npy"), array)
    from video_models.receipts import sha256_file
    store = ReceiptStore(root)
    store.save(ExecutionReceipt(
        run_id="R-npy", exit_status="succeeded", capability="vision.depth",
        output_paths=[str(run_dir / "outputs" / "depth.npy")],
        output_digests={"depth.npy": sha256_file(run_dir / "outputs" / "depth.npy")},
        evidence_kind="fixture"))
    result = runner.invoke(runs_app, ["assess", "R-npy", "--runs-root", str(root)])
    assert result.exit_code == 2, result.output
    assert "no_nan=FAIL" in result.output


def test_runs_assess_unknown_run(tmp_path: Path) -> None:
    result = runner.invoke(runs_app, ["assess", "R-ghost", "--runs-root", str(tmp_path)])
    assert result.exit_code == 1
