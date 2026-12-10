"""VH-03 WP-I/G tests: candidates CLI paths that need no inference.

propose/observe/run-loop execute models and are covered by retained
experiment receipts; here: list/inspect/compare/accept flows and failures.
"""

from __future__ import annotations

from pathlib import Path

from typer.testing import CliRunner

from video_cli.candidates import candidates_app
from video_harness.arena import ArenaStore, AssessmentRecord, CandidateRecord, accept

runner = CliRunner()


def _seed(root: Path) -> None:
    store = ArenaStore(root)
    candidate_set = store.create("arena-demo-v1", spec={"prompt": "lab"})
    candidate_set.candidates = [
        CandidateRecord(id="c00", seed=7, technical_valid=True),
        CandidateRecord(id="c01", seed=8, technical_valid=True),
    ]
    candidate_set.assessments = {
        "c00": AssessmentRecord(candidate_id="c00", evaluator="qwen", pass_rate=1.0),
        "c01": AssessmentRecord(candidate_id="c01", evaluator="qwen", pass_rate=0.0),
    }
    store.save(candidate_set)


def test_list_inspect_compare_accept(tmp_path: Path) -> None:
    root = tmp_path / "arena"
    _seed(root)
    result = runner.invoke(candidates_app, ["list", "--arena-root", str(root)])
    assert result.exit_code == 0, result.output
    assert "arena-demo-v1" in result.output
    result = runner.invoke(candidates_app, ["inspect", "--set", "arena-demo-v1",
                                            "--arena-root", str(root)])
    assert result.exit_code == 0, result.output
    assert "c00" in result.output
    result = runner.invoke(candidates_app, ["compare", "--set", "arena-demo-v1",
                                            "--arena-root", str(root)])
    assert result.exit_code == 0, result.output
    assert "c00" in result.output.splitlines()[1]
    result = runner.invoke(candidates_app, ["accept", "--set", "arena-demo-v1",
                                            "--candidate", "c00", "--by", "owner",
                                            "--rationale", "top advisory rank",
                                            "--arena-root", str(root)])
    assert result.exit_code == 0, result.output
    assert "accepted c00" in result.output


def test_accept_failures_and_unknown_set(tmp_path: Path) -> None:
    root = tmp_path / "arena"
    _seed(root)
    result = runner.invoke(candidates_app, ["inspect", "--set", "ghost",
                                            "--arena-root", str(root)])
    assert result.exit_code == 1
    result = runner.invoke(candidates_app, ["accept", "--set", "arena-demo-v1",
                                            "--candidate", "ghost", "--by", "o",
                                            "--rationale", "r",
                                            "--arena-root", str(root)])
    assert result.exit_code == 1
    assert "not in set" in result.output
    result = runner.invoke(candidates_app, ["accept", "--set", "arena-demo-v1",
                                            "--candidate", "c00", "--by", "",
                                            "--rationale", "r",
                                            "--arena-root", str(root)])
    assert result.exit_code == 1


def test_propose_needs_authorization(tmp_path: Path) -> None:
    result = runner.invoke(candidates_app, ["propose", "--target", "x",
                                            "--prompt", "y",
                                            "--arena-root", str(tmp_path)])
    assert result.exit_code == 2
    assert "--authorize" in result.output
