"""VH-02 work package G (synthetic part): execution governance, receipts,
adapter refusal and failure handling — all with fixture subprocesses.

Nothing here loads a model or runs inference. Fixture scripts stand in
for the Jeveration CLIs; receipts from these tests carry
evidence_kind="fixture" and must never be mistaken for real evidence.
"""

from __future__ import annotations

import sys
import time
from pathlib import Path

import pytest

from video_models.execution import (
    ExecutionError,
    cooldown_remaining_s,
    publish_outputs,
    run_isolated,
)
from video_models.jeveration import DensePredictionRequest, JeverationAdapter
from video_models.receipts import ExecutionReceipt, ReceiptStore, sha256_file
from video_runtime.providers import GenerationRequest, GenerationStatus

PYTHON = sys.executable


def _write(path: Path, text: str) -> Path:
    path.write_text(text, encoding="utf-8")
    return path


def test_run_isolated_success_and_capture(tmp_path: Path) -> None:
    script = _write(tmp_path / "ok.py", "print('hello-stdout')\n")
    run_dir = tmp_path / "run"
    outcome = run_isolated(argv=[PYTHON, str(script)], run_dir=run_dir, timeout_s=30)
    assert outcome.exit_code == 0
    assert outcome.timed_out is False
    assert outcome.wall_s >= 0
    assert "hello-stdout" in (outcome.stdout_path.read_text(encoding="utf-8"))
    assert outcome.cleanup_verified is True


def test_run_isolated_failure_exit_code(tmp_path: Path) -> None:
    script = _write(tmp_path / "fail.py", "import sys; print('boom', file=sys.stderr); sys.exit(3)\n")
    outcome = run_isolated(argv=[PYTHON, str(script)], run_dir=tmp_path / "run", timeout_s=30)
    assert outcome.exit_code == 3
    assert outcome.timed_out is False


def test_run_isolated_timeout_kills_tree(tmp_path: Path) -> None:
    script = _write(tmp_path / "sleep.py", "import time; time.sleep(120)\n")
    start = time.time()
    outcome = run_isolated(argv=[PYTHON, str(script)], run_dir=tmp_path / "run", timeout_s=5)
    assert outcome.timed_out is True
    assert time.time() - start < 60  # kill tree, don't wait out the sleep


def test_run_isolated_cooldown_blocks_retry(tmp_path: Path) -> None:
    root = tmp_path / "runs"
    root.mkdir()
    (root / ".cooldown-jeveration").write_text(f"{time.time():.1f}\n", encoding="utf-8")
    assert cooldown_remaining_s(root, "jeveration") > 0
    with pytest.raises(ExecutionError, match="cooldown active"):
        run_isolated(argv=[PYTHON, "-c", "pass"], run_dir=root / "R-x",
                     timeout_s=10, cooldown_adapter="jeveration")


def test_publish_outputs_atomic_on_missing(tmp_path: Path) -> None:
    staging = tmp_path / "staging"
    staging.mkdir()
    (staging / "a.png").write_bytes(b"x" * 10)
    with pytest.raises(ExecutionError, match="refusing to publish"):
        publish_outputs(staging, tmp_path / "outputs", ["a.png", "absent.png"])
    assert not (tmp_path / "outputs").exists() or not any((tmp_path / "outputs").iterdir())


def test_publish_outputs_contained(tmp_path: Path) -> None:
    staging = tmp_path / "staging"
    staging.mkdir()
    (staging / "a.png").write_bytes(b"x" * 10)
    published = publish_outputs(staging, tmp_path / "outputs", ["a.png"])
    assert published[0].parent == (tmp_path / "outputs").resolve()


def test_receipt_store_round_trip_and_index(tmp_path: Path) -> None:
    store = ReceiptStore(tmp_path / "runs")
    receipt = ExecutionReceipt(run_id="R-test-1", exit_status="failed",
                               error="fixture", evidence_kind="fixture")
    saved = store.save(receipt)
    assert saved.is_file()
    assert store.get("R-test-1").error == "fixture"
    assert store.list_ids() == ["R-test-1"]
    with pytest.raises(Exception, match="unknown run"):
        store.get("R-nope")


def _fixture_adapter(tmp_path: Path) -> JeverationAdapter:
    install = tmp_path / "install"
    install.mkdir()
    (install / "generate.py").write_text(
        "import argparse, os\n"
        "ap = argparse.ArgumentParser()\n"
        "ap.add_argument('--weights'); ap.add_argument('--decoder')\n"
        "ap.add_argument('--prompt'); ap.add_argument('--seed')\n"
        "ap.add_argument('--out')\n"
        "a = ap.parse_args()\n"
        "os.makedirs(a.out, exist_ok=True)\n"
        "open(os.path.join(a.out, '00000.png'), 'wb').write(b'\\x89PNG\\r\\n\\x1a\\n' + b'0' * 2000)\n",
        encoding="utf-8")
    for name in ("weights.pt", "decoder.pt", "source_decoder.pt"):
        (install / name).write_bytes(b"fixture")
    return JeverationAdapter(
        installation=install, python=Path(PYTHON),
        weights=install / "weights.pt", decoder=install / "decoder.pt",
        source_decoder=install / "source_decoder.pt",
        receipts=ReceiptStore(tmp_path / "runs"),
        model_id="fixture-jeveration", evidence_kind="fixture")


def test_adapter_refuses_without_authorization(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("VIDEO_ALLOW_GENERATIVE", raising=False)
    adapter = _fixture_adapter(tmp_path)
    result = adapter.submit(
        GenerationRequest(id="r1", kind="image", prompt="a lab"), allow_inference=True)
    assert result.status == GenerationStatus.REFUSED
    assert "not authorized" in (result.error or "")
    receipt = adapter.receipts.get(adapter.receipts.list_ids()[0])
    assert receipt.exit_status == "refused"
    assert receipt.evidence_kind == "fixture"


def test_adapter_rejects_unsupported_kind(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("VIDEO_ALLOW_GENERATIVE", "1")
    adapter = _fixture_adapter(tmp_path)
    result = adapter.submit(
        GenerationRequest(id="r2", kind="video", prompt="a movie"), allow_inference=True)
    assert result.status == GenerationStatus.FAILED
    assert "kind=image only" in (result.error or "")


def test_adapter_rejects_unknown_task(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("VIDEO_ALLOW_GENERATIVE", "1")
    adapter = _fixture_adapter(tmp_path)
    result = adapter.submit(
        GenerationRequest(id="r3", kind="image", prompt="x",
                          conditioning={"jeveration_task": "teleport"}),
        allow_inference=True)
    assert result.status == GenerationStatus.FAILED
    assert "unsupported jeveration task" in (result.error or "")


def test_adapter_fixture_success_end_to_end(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("VIDEO_ALLOW_GENERATIVE", "1")
    adapter = _fixture_adapter(tmp_path)
    result = adapter.submit(
        GenerationRequest(id="r4", kind="image", prompt="a laboratory", seed=7),
        allow_inference=True)
    assert result.status == GenerationStatus.SUCCEEDED, result.error
    assert len(result.outputs) == 1
    assert Path(result.outputs[0]).is_file()
    assert result.cost.wall_s is not None and result.cost.wall_s >= 0
    assert result.provenance.seed == 7
    run_id = adapter.receipts.list_ids()[0]
    assert result.provenance.params.get("run_id") == run_id
    receipt = adapter.receipts.get(run_id)
    assert receipt.exit_status == "succeeded"
    assert receipt.output_digests
    assert receipt.evidence_kind == "fixture"
    assert receipt.peak_gpu_mem_mb is None or receipt.peak_gpu_mem_mb >= 0
    assert "never zero" in receipt.measurement_notes or "sampling" in receipt.measurement_notes


def test_dense_rejects_unknown_tasks_without_inference(tmp_path: Path) -> None:
    adapter = _fixture_adapter(tmp_path)
    result = adapter.predict_dense(
        DensePredictionRequest(id="d1", image="whatever.png", tasks=["teleport"]))
    assert result.status == GenerationStatus.FAILED
    assert "unknown dense tasks" in (result.error or "")


def test_dense_refuses_without_authorization(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("VIDEO_ALLOW_GENERATIVE", raising=False)
    adapter = _fixture_adapter(tmp_path)
    result = adapter.predict_dense(
        DensePredictionRequest(id="d2", image="whatever.png", tasks=["depth"]),
        allow_inference=True)
    assert result.status == GenerationStatus.REFUSED


def test_sha256_file(tmp_path: Path) -> None:
    target = tmp_path / "blob.bin"
    target.write_bytes(b"abc")
    assert sha256_file(target) == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
