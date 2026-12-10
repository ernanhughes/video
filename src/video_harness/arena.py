"""VH-03 WP-I: minimal Shot Arena — candidate comparison representation.

A CandidateSet freezes one scene specification and records everything that
happened around it: generated candidates, technical validation, independent
blind observations, deterministic alignment, an ADVISORY ranking, and —
only by explicit human action — an acceptance decision.

States are explicit and ordered: generated -> technically valid ->
semantically assessed -> recommended -> human accepted -> production
admitted. A recommended candidate is never automatically accepted; a human
acceptance without assessments is recorded as such (and flagged).
"""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

from pydantic import BaseModel, Field


class ArenaError(RuntimeError):
    pass


class CandidateRecord(BaseModel):
    id: str = Field(min_length=1)
    generator: str = ""
    request_fingerprint: str = ""
    seed: int | None = None
    prompt: str = ""
    artifact_path: str = ""
    artifact_digest: str = ""
    technical_valid: bool | None = None
    technical_notes: str = ""
    created_run: str = ""


class AssessmentRecord(BaseModel):
    candidate_id: str = Field(min_length=1)
    evaluator: str = ""
    observation: dict = Field(default_factory=dict)
    verdicts: list[dict] = Field(default_factory=list)
    pass_rate: float | None = None
    evaluation_run: str = ""
    identity: dict = Field(default_factory=dict)


class RankingEntry(BaseModel):
    candidate_id: str
    score: float | None = None
    basis: str = ""


class HumanDecision(BaseModel):
    accepted_id: str | None = None
    rationale: str = ""
    decided_by: str = ""
    decided_at: str = ""


class CandidateSet(BaseModel):
    id: str = Field(min_length=1)
    spec: dict = Field(default_factory=dict)
    candidates: list[CandidateRecord] = Field(default_factory=list)
    assessments: dict[str, AssessmentRecord] = Field(default_factory=dict)
    ranking: list[RankingEntry] = Field(default_factory=list)
    human_decision: HumanDecision | None = None
    created_at: str = ""


class ArenaStore:
    def __init__(self, root: Path):
        self.root = root
        self.root.mkdir(parents=True, exist_ok=True)

    def _path(self, set_id: str) -> Path:
        candidate = (self.root / f"{set_id}.json").resolve()
        if self.root.resolve() not in candidate.parents:
            raise ArenaError(f"set id escapes arena root: {set_id}")
        return candidate

    def save(self, candidate_set: CandidateSet) -> Path:
        path = self._path(candidate_set.id)
        path.write_text(candidate_set.model_dump_json(indent=2) + "\n", encoding="utf-8")
        return path

    def load(self, set_id: str) -> CandidateSet:
        path = self._path(set_id)
        if not path.is_file():
            raise ArenaError(f"unknown candidate set: {set_id}")
        return CandidateSet.model_validate_json(path.read_text(encoding="utf-8"))

    def list_ids(self) -> list[str]:
        return sorted(path.stem for path in self.root.glob("*.json"))

    def create(self, set_id: str, spec: dict) -> CandidateSet:
        if self._path(set_id).exists():
            raise ArenaError(f"candidate set already exists: {set_id}")
        candidate_set = CandidateSet(
            id=set_id, spec=spec,
            created_at=datetime.now(timezone.utc).isoformat(timespec="seconds"))
        self.save(candidate_set)
        return candidate_set


def rank_advisory(candidate_set: CandidateSet) -> list[RankingEntry]:
    """Deterministic advisory ranking. Human acceptance is a separate step."""
    scored = []
    for candidate in candidate_set.candidates:
        assessment = candidate_set.assessments.get(candidate.id)
        if assessment is None or assessment.pass_rate is None:
            scored.append(RankingEntry(
                candidate_id=candidate.id, score=None,
                basis="unassessed: no blind observation aligned"))
            continue
        scored.append(RankingEntry(
            candidate_id=candidate.id, score=assessment.pass_rate,
            basis=(f"pass_rate={assessment.pass_rate:.2f} "
                   f"({'technically valid' if candidate.technical_valid else 'technical issues'})")))
    scored.sort(key=lambda entry: (
        entry.score is None, -(entry.score or 0.0), entry.candidate_id))
    candidate_set.ranking = scored
    return scored


def accept(candidate_set: CandidateSet, candidate_id: str, *, by: str,
           rationale: str) -> HumanDecision:
    ids = {candidate.id for candidate in candidate_set.candidates}
    if candidate_id not in ids:
        raise ArenaError(f"candidate {candidate_id!r} not in set {candidate_set.id!r}")
    if not by or not rationale:
        raise ArenaError("acceptance requires a decider and a rationale")
    assessed = candidate_id in candidate_set.assessments
    decision = HumanDecision(
        accepted_id=candidate_id,
        rationale=rationale + ("" if assessed
                              else " [WARNING: accepted without blind assessment]"),
        decided_by=by,
        decided_at=datetime.now(timezone.utc).isoformat(timespec="seconds"))
    candidate_set.human_decision = decision
    return decision
