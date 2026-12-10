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


# --- VH-08R closure #5: reuse is bound to execution configuration ---

def _reuse_fixture(tmp_path: Path):
    from video_cli.candidates import _candidate_reusable
    from video_models.receipts import sha256_file
    from video_runtime.providers import GenerationRequest, ResourceBudget

    artifact = tmp_path / "artifact.png"
    artifact.write_bytes(b"\x89PNG fixture bytes")
    request = GenerationRequest(
        id="cand-abc", kind="image", prompt="a portrait",
        seed=7, conditioning={"jeveration_task": "text_to_image"},
        budget=ResourceBudget(max_wall_s=60))
    record = CandidateRecord(
        id="c00", generator="jeveration-local",
        request_fingerprint=request.fingerprint, seed=7,
        prompt=request.prompt, artifact_path=str(artifact),
        artifact_digest=sha256_file(artifact), technical_valid=True,
        execution_identity="exec-identity")
    return _candidate_reusable, request, record, artifact


def test_reuse_true_when_full_configuration_matches(tmp_path: Path) -> None:
    reusable, request, record, _ = _reuse_fixture(tmp_path)
    assert reusable(record, "jeveration-local", request, {}, "exec-identity") is True


def test_reuse_false_when_model_differs(tmp_path: Path) -> None:
    reusable, request, record, _ = _reuse_fixture(tmp_path)
    assert reusable(record, "some-other-model", request, {}, "exec-identity") is False


def test_reuse_false_when_request_fingerprint_differs(tmp_path: Path) -> None:
    from video_runtime.providers import GenerationRequest, ResourceBudget

    reusable, _request, record, _ = _reuse_fixture(tmp_path)
    different = GenerationRequest(
        id="cand-abc", kind="image", prompt="a different portrait",
        seed=7, conditioning={"jeveration_task": "text_to_image"},
        budget=ResourceBudget(max_wall_s=60))
    assert different.fingerprint != record.request_fingerprint
    assert reusable(record, "jeveration-local", different, {}, "exec-identity") is False


def test_reuse_false_when_seed_or_conditioning_differs(tmp_path: Path) -> None:
    from video_runtime.providers import GenerationRequest, ResourceBudget

    reusable, _request, record, _ = _reuse_fixture(tmp_path)
    other_seed = GenerationRequest(
        id="cand-abc", kind="image", prompt="a portrait", seed=8,
        conditioning={"jeveration_task": "text_to_image"},
        budget=ResourceBudget(max_wall_s=60))
    assert reusable(record, "jeveration-local", other_seed, {}, "exec-identity") is False
    other_cond = GenerationRequest(
        id="cand-abc", kind="image", prompt="a portrait", seed=7,
        conditioning={"jeveration_task": "hed"},
        budget=ResourceBudget(max_wall_s=60))
    assert reusable(record, "jeveration-local", other_cond, {}, "exec-identity") is False


def test_reuse_false_when_artifact_missing_or_altered(tmp_path: Path) -> None:
    reusable, request, record, artifact = _reuse_fixture(tmp_path)
    artifact.write_bytes(b"tampered bytes")
    assert reusable(record, "jeveration-local", request, {}, "exec-identity") is False
    artifact.unlink()
    assert reusable(record, "jeveration-local", request, {}, "exec-identity") is False


def test_reuse_false_when_adapter_or_checkpoint_identity_differs(tmp_path: Path) -> None:
    reusable, request, record, _ = _reuse_fixture(tmp_path)
    # Same model/fingerprint/digest but a different adapter version or
    # checkpoint digest must force regeneration.
    assert reusable(record, "jeveration-local", request, {}, "other-exec") is False


def test_execution_identity_binds_adapter_and_checkpoint() -> None:
    from types import SimpleNamespace

    from video_cli.candidates import _execution_identity
    from video_runtime.providers import GenerationRequest, ResourceBudget

    request = GenerationRequest(
        id="cand-abc", kind="image", prompt="a portrait", seed=7,
        conditioning={"jeveration_task": "text_to_image"},
        budget=ResourceBudget(max_wall_s=60))
    base = SimpleNamespace(
        adapter="jeveration", adapter_version="0.1",
        checkpoint=SimpleNamespace(
            repo="repo", revision="rev", digests={"w.pt": "aaa"}))
    same = SimpleNamespace(
        adapter="jeveration", adapter_version="0.1",
        checkpoint=SimpleNamespace(
            repo="repo", revision="rev", digests={"w.pt": "aaa"}))
    changed_digest = SimpleNamespace(
        adapter="jeveration", adapter_version="0.1",
        checkpoint=SimpleNamespace(
            repo="repo", revision="rev", digests={"w.pt": "bbb"}))
    changed_adapter = SimpleNamespace(
        adapter="jeveration", adapter_version="0.2",
        checkpoint=SimpleNamespace(
            repo="repo", revision="rev", digests={"w.pt": "aaa"}))
    identity = _execution_identity("jeveration-local", base, request)
    assert identity == _execution_identity("jeveration-local", same, request)
    assert identity != _execution_identity("jeveration-local", changed_digest, request)
    assert identity != _execution_identity("jeveration-local", changed_adapter, request)

