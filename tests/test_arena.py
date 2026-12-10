"""VH-03 WP-I/G tests: arena ranking/acceptance + lease/arena failure paths.

All fixtures. Real observations are retained receipts, not unit tests.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from video_harness.arena import (
    ArenaError,
    ArenaStore,
    AssessmentRecord,
    CandidateRecord,
    accept,
    rank_advisory,
)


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
    assert [entry.candidate_id for entry in ranking] == ["c1", "c2", "c3"]
    assert ranking[2].score is None
    assert "unassessed" in ranking[2].basis
    assert "advisory" not in ranking[0].basis  # basis describes the score, not authority
    store.save(candidate_set)
    assert store.load("arena-bench001-v1").ranking[0].candidate_id == "c1"


def test_accept_requires_decider_rationale_and_membership(tmp_path: Path) -> None:
    _, candidate_set = _set(tmp_path)
    with pytest.raises(ArenaError, match="not in set"):
        accept(candidate_set, "ghost", by="owner", rationale="x")
    with pytest.raises(ArenaError, match="decider and a rationale"):
        accept(candidate_set, "c1", by="", rationale="")
    decision = accept(candidate_set, "c1", by="owner", rationale="matches rubric")
    assert decision.accepted_id == "c1"
    assert "WARNING" not in decision.rationale


def test_identity_evidence_rides_along_without_verdicts(tmp_path: Path) -> None:
    from video_harness.arena import AssessmentRecord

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
    assert "WARNING" in decision.rationale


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
