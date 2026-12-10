"""VH-03 WP-K/D tests: cost estimation from fixtures, lease CLI read-only."""

from __future__ import annotations

from pathlib import Path

from typer.testing import CliRunner

from video_cli.models import models_app
from video_harness.costs import estimate_batch
from video_models.receipts import ExecutionReceipt, ReceiptStore

runner = CliRunner()


def _store(tmp_path: Path) -> ReceiptStore:
    store = ReceiptStore(tmp_path / "runs")
    for index, wall in enumerate((60.0, 80.0, 100.0)):
        store.save(ExecutionReceipt(
            run_id=f"R-{index}", model_id="m", capability="text_to_image",
            exit_status="succeeded", wall_s=wall, evidence_kind="fixture"))
    store.save(ExecutionReceipt(
        run_id="R-fail", model_id="m", capability="text_to_image",
        exit_status="failed", wall_s=10.0, evidence_kind="fixture"))
    return store


def test_estimate_batch_uses_only_successes(tmp_path: Path) -> None:
    estimate = estimate_batch(_store(tmp_path), "m", "text_to_image", 6)
    assert estimate["per_unit_s"]["n"] == 3
    assert estimate["per_unit_s"]["mean"] == 80.0
    assert estimate["projected_total_s"]["mean"] == 480.0
    warmed = estimate_batch(_store(tmp_path), "m", "text_to_image", 6,
                            warm_saving_s=40.0)
    assert warmed["projected_total_s"]["mean"] == 240.0


def test_estimate_no_data_errors(tmp_path: Path) -> None:
    store = ReceiptStore(tmp_path / "runs")
    estimate = estimate_batch(store, "ghost", "text_to_image", 6)
    assert "error" in estimate


def test_leases_status_read_only(tmp_path: Path) -> None:
    result = runner.invoke(models_app, ["leases", "--runs-root", str(tmp_path)])
    assert result.exit_code == 0, result.output
    assert "GPU lease: free" in result.output
