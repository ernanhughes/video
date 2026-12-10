"""VH-03 WP-I/G tests: arena ranking/acceptance + lease/arena failure paths.

All fixtures. Real observations are retained receipts, not unit tests.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

from video_harness.arena import (
    ArenaError,
    ArenaStore,
    AssessmentRecord,
    CandidateRecord,
    accept,
    admit_to_production,
    rank_advisory,
)

PYTHON = sys.executable


def _set(tmp_path: Path):
    store = ArenaStore(tmp_path / "arena")
    candidate_set = store.create("arena-bench001-v1", spec={"prompt": "portrait"})
    candidate_set.candidates = [
        CandidateRecord(id="c1", technical_valid=True),
        CandidateRecord(id="c2", technical_valid=False),
        CandidateRecord(id="c3", technical_valid=True),
    ]
    candidate_set.assessments = {
        "c1": AssessmentRecord(candidate_id="c1", evaluator="qwen", pass_rate=1.0),
        "c2": AssessmentRecord(candidate_id="c2", evaluator="qwen", pass_rate=0.5),
    }
    store.save(candidate_set)
    return store, candidate_set


def test_ranking_orders_by_pass_rate_then_unassessed(tmp_path: Path) -> None:
    store, candidate_set = _set(tmp_path)
    ranking = rank_advisory(candidate_set)
    # Technically valid candidates rank before technically invalid ones,
    # regardless of score: c1 (valid, 1.0), c3 (valid, unassessed), then
    # c2 (invalid, 0.5). An invalid candidate never outranks a valid one.
    assert [entry.candidate_id for entry in ranking] == ["c1", "c3", "c2"]
    assert ranking[2].score == 0.5
    assert "technical issues" in ranking[2].basis
    assert "unassessed" in ranking[1].basis
    store.save(candidate_set)
    assert store.load("arena-bench001-v1").ranking[0].candidate_id == "c1"


def test_ranking_invalid_never_outranks_valid(tmp_path: Path) -> None:
    store = ArenaStore(tmp_path / "arena")
    candidate_set = store.create("arena-invalid-v1", spec={"prompt": "x"})
    candidate_set.candidates = [
        CandidateRecord(id="high-invalid", technical_valid=False),
        CandidateRecord(id="low-valid", technical_valid=True),
    ]
    candidate_set.assessments = {
        "high-invalid": AssessmentRecord(
            candidate_id="high-invalid", evaluator="qwen", pass_rate=0.99),
        "low-valid": AssessmentRecord(
            candidate_id="low-valid", evaluator="qwen", pass_rate=0.5),
    }
    ranking = rank_advisory(candidate_set)
    assert [entry.candidate_id for entry in ranking] == ["low-valid", "high-invalid"]


def test_admit_to_production_requires_validation_and_assessment(tmp_path: Path) -> None:
    _, candidate_set = _set(tmp_path)
    # c2 is technically invalid -> admission must be refused.
    with pytest.raises(ArenaError, match="not technically valid"):
        admit_to_production(candidate_set, "c2", by="owner", rationale="r")
    # c1 is valid and assessed -> admission succeeds.
    admission = admit_to_production(candidate_set, "c1", by="owner", rationale="r")
    assert admission.candidate_id == "c1"
    assert admission.technically_valid is True
    assert admission.semantically_assessed is True
    c1 = next(c for c in candidate_set.candidates if c.id == "c1")
    assert c1.status == "production_admitted"
    assert c1.production_admitted is True
    assert candidate_set.production_admission is not None


def test_admit_to_production_refuses_unassessed(tmp_path: Path) -> None:
    _, candidate_set = _set(tmp_path)
    # c3 is technically valid but has no assessment.
    with pytest.raises(ArenaError, match="no semantic assessment"):
        admit_to_production(candidate_set, "c3", by="owner", rationale="r")


def test_accept_without_assessment_is_flagged(tmp_path: Path) -> None:
    _, candidate_set = _set(tmp_path)
    # c3 is valid but unassessed; acceptance should be flagged, not silent.
    decision = accept(candidate_set, "c3", by="owner", rationale="looks fine")
    assert "without semantic assessment" in decision.rationale
    c3 = next(c for c in candidate_set.candidates if c.id == "c3")
    assert c3.status == "technically_valid"  # advanced, not production_admitted


def test_arena_save_atomic_bumps_revision(tmp_path: Path) -> None:
    store = ArenaStore(tmp_path / "arena")
    candidate_set = store.create("arena-rev-v1", spec={"prompt": "x"})
    first_revision = candidate_set.revision
    assert first_revision >= 1
    candidate_set.candidates.append(
        CandidateRecord(id="c9", technical_valid=True))
    store.save(candidate_set)
    reloaded = store.load("arena-rev-v1")
    assert reloaded.revision == first_revision + 1
    assert len(reloaded.candidates) == 1  # c9 persisted


def test_arena_update_rejects_stale_revision(tmp_path: Path) -> None:
    store = ArenaStore(tmp_path / "arena")
    candidate_set = store.create("arena-concurrent-v1", spec={"prompt": "x"})
    revision = candidate_set.revision
    # Simulate another agent advancing the stored revision.
    other = store.load("arena-concurrent-v1")
    other.candidates.append(CandidateRecord(id="c-other", technical_valid=True))
    store.save(other)  # stored revision now revision + 1
    # This candidate_set still holds the old revision -> update must refuse.
    candidate_set.candidates.append(CandidateRecord(id="c-stale", technical_valid=True))
    with pytest.raises(ArenaError, match="concurrent modification"):
        store.update(candidate_set, expected_revision=revision)
    # The stale update was not applied.
    assert store.load("arena-concurrent-v1").candidates[-1].id == "c-other"


def test_arena_persistence_and_unknown_set(tmp_path: Path) -> None:
    store = ArenaStore(tmp_path / "arena")
    with pytest.raises(ArenaError, match="unknown candidate set"):
        store.load("ghost")
    store.create("s1", spec={})
    with pytest.raises(ArenaError, match="already exists"):
        store.create("s1", spec={})
    assert store.list_ids() == ["s1"]
    with pytest.raises(ArenaError, match="escapes"):
        store.load("../escape")


def test_accept_requires_decider_rationale_and_membership(tmp_path: Path) -> None:
    _, candidate_set = _set(tmp_path)
    with pytest.raises(ArenaError, match="not in set"):
        accept(candidate_set, "ghost", by="owner", rationale="x")
    with pytest.raises(ArenaError, match="decider and a rationale"):
        accept(candidate_set, "c1", by="", rationale="")
    decision = accept(candidate_set, "c1", by="owner", rationale="matches rubric")
    assert decision.accepted_id == "c1"
    assert "WARNING" not in decision.rationale


_UPDATE_SNIPPET = (
    "import json, sys\n"
    "sys.path.insert(0, 'src')\n"
    "from pathlib import Path\n"
    "from video_harness.arena import ArenaStore, ArenaError, CandidateRecord\n"
    "root = Path(sys.argv[1]); expected = int(sys.argv[2]); tag = sys.argv[3]\n"
    "store = ArenaStore(root)\n"
    "cs = store.load('race-v1')\n"
    "cs.candidates.append(CandidateRecord(id=tag, technical_valid=True))\n"
    "try:\n"
    "    store.update(cs, expected_revision=expected)\n"
    "    print(json.dumps({\"ok\": True, \"tag\": tag}))\n"
    "except ArenaError as exc:\n"
    "    print(json.dumps({\"ok\": False, \"tag\": tag, \"error\": str(exc)}))\n"
)


def test_simultaneous_arena_updates_only_one_succeeds(tmp_path: Path) -> None:
    """Two real processes updating the same revision: exactly one succeeds."""
    root = tmp_path / "arena"
    store = ArenaStore(root)
    created = store.create("race-v1", spec={"prompt": "x"})
    expected = created.revision

    procs = [
        subprocess.Popen(
            [PYTHON, "-c", _UPDATE_SNIPPET, str(root), str(expected), tag],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        for tag in ("agent-a", "agent-b")
    ]
    results = []
    for proc in procs:
        stdout, stderr = proc.communicate(timeout=60)
        assert stdout.strip(), stderr
        results.append(json.loads(stdout.strip()))

    wins = [r for r in results if r["ok"]]
    losses = [r for r in results if not r["ok"]]
    assert len(wins) == 1, f"expected exactly one winner, got {results}"
    assert len(losses) == 1
    assert "concurrent modification" in losses[0]["error"]
    # The stored record contains only the winning write, not both.
    final = store.load("race-v1")
    assert len(final.candidates) == 1
    assert final.candidates[0].id == wins[0]["tag"]
    assert final.revision == expected + 1


def test_identity_evidence_rides_along_without_verdicts(tmp_path: Path) -> None:
    _, candidate_set = _set(tmp_path)
    candidate_set.assessments["c1"] = AssessmentRecord(
        candidate_id="c1", evaluator="qwen", pass_rate=0.5,
        identity={"clip_cosine": 0.72, "haar_face_count": 1})
    ranking = rank_advisory(candidate_set)
    assert ranking[0].candidate_id == "c1"
    assert candidate_set.assessments["c1"].identity["clip_cosine"] == 0.72


def test_accept_unassessed_flags_warning(tmp_path: Path) -> None:
    _, candidate_set = _set(tmp_path)
    decision = accept(candidate_set, "c3", by="owner", rationale="looks fine")
    assert "without semantic assessment" in decision.rationale
