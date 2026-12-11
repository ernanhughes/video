"""VH-03 WP-I: minimal Shot Arena — candidate comparison representation.

A CandidateSet freezes one scene specification and records everything that
happened around it: generated candidates, technical validation, independent
blind observations, deterministic alignment, an ADVISORY ranking, and —
only by explicit human action — an acceptance decision.

States are explicit and ordered:

    generated -> technically valid -> semantically assessed ->
    eligible for recommendation -> human approved -> production admitted

A recommended candidate is never automatically accepted; a human acceptance
without assessments is recorded as such (and flagged). A technically invalid
candidate may be retained for research or selected as an artistic reference,
but it must never be admitted into a production or outrank a valid one.

Persistence is atomic (temp file + os.replace) and revision-checked:
concurrent load/modify/overwrite cycles raise ArenaError instead of
silently losing one agent's update.
"""

from __future__ import annotations

import os
from datetime import datetime, timezone
from pathlib import Path

from pydantic import BaseModel, Field

from video_harness.leases import _FileLock


class ArenaError(RuntimeError):
    pass


# Ordered lifecycle states. Later states imply all earlier ones.
CANDIDATE_STATES = (
    "generated",
    "technically_valid",
    "semantically_assessed",
    "eligible",
    "human_approved",
    "production_admitted",
)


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
    execution_identity: str = ""  # adapter+checkpoint+request digest
    representation: str = "raster"  # "raster" | "vector" | "geometry"
    approach: str = ""  # e.g. direct-svg, constrained-svg, operations
    # Lifecycle
    status: str = "generated"  # one of CANDIDATE_STATES
    technically_validated_at: str | None = None
    semantically_assessed_at: str | None = None
    eligible_for_recommendation: bool = False
    human_approved: bool = False
    production_admitted: bool = False


class AssessmentRecord(BaseModel):
    candidate_id: str = Field(min_length=1)
    evaluator: str = ""
    observation: dict = Field(default_factory=dict)
    verdicts: list[dict] = Field(default_factory=list)
    pass_rate: float | None = None
    evaluation_run: str = ""
    identity: dict = Field(default_factory=dict)
    representation: str = "raster"
    vector_metrics: dict = Field(default_factory=dict)
    editability: dict = Field(default_factory=dict)


class RankingEntry(BaseModel):
    candidate_id: str
    score: float | None = None
    basis: str = ""


class HumanDecision(BaseModel):
    accepted_id: str | None = None
    rationale: str = ""
    decided_by: str = ""
    decided_at: str = ""


class ProductionAdmission(BaseModel):
    candidate_id: str
    admitted_by: str
    rationale: str
    admitted_at: str = ""
    technically_valid: bool = False
    semantically_assessed: bool = False


class CandidateSet(BaseModel):
    id: str = Field(min_length=1)
    spec: dict = Field(default_factory=dict)
    candidates: list[CandidateRecord] = Field(default_factory=list)
    assessments: dict[str, AssessmentRecord] = Field(default_factory=dict)
    ranking: list[RankingEntry] = Field(default_factory=list)
    human_decision: HumanDecision | None = None
    production_admission: ProductionAdmission | None = None
    created_at: str = ""
    revision: int = 0


class ArenaStore:
    def __init__(self, root: Path):
        self.root = root
        self.root.mkdir(parents=True, exist_ok=True)

    def _path(self, set_id: str) -> Path:
        candidate = (self.root / f"{set_id}.json").resolve()
        if self.root.resolve() not in candidate.parents:
            raise ArenaError(f"set id escapes arena root: {set_id}")
        return candidate

    def _tmp_path(self, set_id: str) -> Path:
        return self._path(set_id).with_name(f"{set_id}.{os.getpid()}.tmp")

    def _lock_path(self, set_id: str) -> Path:
        return self.root / f"{set_id}.lock"

    def save(self, candidate_set: CandidateSet) -> Path:
        """Atomically persist the candidate set and bump its revision.

        Writes to a unique temp file then os.replace, so a crash or
        concurrent writer never leaves a partially-written record. Every
        save increments the revision, which enables optimistic concurrency
        control via `update`.
        """
        path = self._path(candidate_set.id)
        if self.root.resolve() not in path.parents:
            raise ArenaError(f"set id escapes arena root: {candidate_set.id}")
        candidate_set.revision = (candidate_set.revision or 0) + 1
        if not candidate_set.created_at:
            candidate_set.created_at = datetime.now(timezone.utc).isoformat(
                timespec="seconds")
        payload = candidate_set.model_dump_json(indent=2) + "\n"
        tmp = self._tmp_path(candidate_set.id)
        try:
            tmp.write_text(payload, encoding="utf-8")
            os.replace(tmp, path)
        except OSError as exc:
            raise ArenaError(f"arena write failed: {exc}") from exc
        return path

    def load(self, set_id: str) -> CandidateSet:
        path = self._path(set_id)
        if not path.is_file():
            raise ArenaError(f"unknown candidate set: {set_id}")
        return CandidateSet.model_validate_json(
            path.read_text(encoding="utf-8"))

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

    def update(self, candidate_set: CandidateSet,
               expected_revision: int) -> Path:
        """Persist with optimistic concurrency control.

        Raises ArenaError if the stored revision differs from
        `expected_revision`, which means another process or agent modified
        the record since it was loaded — the update is rejected to avoid a
        lost update. Callers should reload, re-apply, and retry.

        The load-check-write cycle is held under an interprocess lock so
        that simultaneous updaters serialize: the first to write bumps the
        revision and the second is rejected, never both succeeding.
        """
        lock = _FileLock(self._lock_path(candidate_set.id))
        with lock:
            current = self.load(candidate_set.id)
            if (current.revision or 0) != expected_revision:
                raise ArenaError(
                    f"concurrent modification on candidate set {candidate_set.id}: "
                    f"expected revision {expected_revision}, "
                    f"stored revision {current.revision}")
            candidate_set.revision = expected_revision
            return self.save(candidate_set)  # save increments to expected+1


def _candidate_by_id(candidate_set: CandidateSet) -> dict[str, CandidateRecord]:
    return {c.id: c for c in candidate_set.candidates}


def _assessment_tier(candidate: CandidateRecord | None,
                     assessment: AssessmentRecord | None) -> int:
    """Ranking tier: technically valid + assessed candidates rank first.

    A technically invalid candidate never outranks a technically valid one,
    regardless of score.
    """
    tech_valid = bool(candidate and candidate.technical_valid)
    assessed = bool(assessment and assessment.pass_rate is not None)
    if tech_valid and assessed:
        return 0  # eligible for recommendation
    if tech_valid:
        return 1  # technically valid, awaiting assessment
    if assessed:
        return 2  # assessed but technically invalid
    return 3  # neither technically valid nor assessed


def rank_advisory(candidate_set: CandidateSet) -> list[RankingEntry]:
    """Deterministic advisory ranking. Human acceptance is a separate step.

    Ordering:
      1. technically valid AND semantically assessed (eligible), by pass rate
      2. technically valid, not yet assessed
      3. assessed but technically invalid
      4. neither technically valid nor assessed
    Within a tier, higher pass rate ranks first; unassessed (None) scores
    rank last within their tier. Technical validity is the primary key so a
    technically invalid candidate can never outrank a valid one.
    """
    scored: list[tuple[tuple, RankingEntry]] = []
    for candidate in candidate_set.candidates:
        assessment = candidate_set.assessments.get(candidate.id)
        score = assessment.pass_rate if assessment else None
        tier = _assessment_tier(candidate, assessment)
        basis_parts = [f"tier={tier}"]
        if candidate.technical_valid is not None:
            basis_parts.append(
                "technically valid" if candidate.technical_valid
                else "technical issues")
        if assessment is None or assessment.pass_rate is None:
            basis_parts.append("unassessed: no blind observation aligned")
        else:
            basis_parts.append(f"pass_rate={assessment.pass_rate:.2f}")
        scored.append((
            (tier, score is None, -(score or 0.0), candidate.id),
            RankingEntry(
                candidate_id=candidate.id, score=score,
                basis="; ".join(basis_parts))))
    scored.sort(key=lambda item: item[0])
    candidate_set.ranking = [entry for _, entry in scored]
    return candidate_set.ranking


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _state_index(status: str | None) -> int:
    if status in CANDIDATE_STATES:
        return CANDIDATE_STATES.index(status)
    return 0


def advance(candidate: CandidateRecord, state: str) -> None:
    """Advance a candidate through the lifecycle, never backwards."""
    if state not in CANDIDATE_STATES:
        raise ArenaError(f"unknown candidate state: {state}")
    if _state_index(state) <= _state_index(candidate.status):
        return  # already at or beyond this state
    candidate.status = state
    now = _now()
    if state == "technically_valid":
        candidate.technically_validated_at = now
    elif state == "semantically_assessed":
        candidate.semantically_assessed_at = now
    elif state == "eligible":
        candidate.eligible_for_recommendation = True
    elif state == "human_approved":
        candidate.human_approved = True
    elif state == "production_admitted":
        candidate.production_admitted = True


def is_eligible(candidate: CandidateRecord) -> bool:
    return candidate.status in ("eligible", "human_approved",
                                "production_admitted")


def admit_to_production(candidate_set: CandidateSet, candidate_id: str,
                        *, by: str, rationale: str) -> ProductionAdmission:
    """Admit a candidate into production.

    Requires the candidate to be technically valid AND semantically assessed.
    Human preference alone is not sufficient for production admission.
    """
    by_id = _candidate_by_id(candidate_set)
    if candidate_id not in by_id:
        raise ArenaError(f"candidate {candidate_id!r} not in set {candidate_set.id!r}")
    candidate = by_id[candidate_id]
    assessment = candidate_set.assessments.get(candidate_id)
    technically_valid = bool(candidate.technical_valid)
    semantically_assessed = bool(
        assessment is not None and assessment.pass_rate is not None)
    if not technically_valid:
        raise ArenaError(
            f"candidate {candidate_id} is not technically valid; "
            "refusing production admission")
    if not semantically_assessed:
        raise ArenaError(
            f"candidate {candidate_id} has no semantic assessment; "
            "refusing production admission")
    advance(candidate, "production_admitted")
    admission = ProductionAdmission(
        candidate_id=candidate_id, admitted_by=by, rationale=rationale,
        admitted_at=_now(), technically_valid=technically_valid,
        semantically_assessed=semantically_assessed)
    candidate_set.production_admission = admission
    return admission


def accept(candidate_set: CandidateSet, candidate_id: str, *, by: str,
           rationale: str) -> HumanDecision:
    """Record an explicit human acceptance (never automatic).

    Acceptance records a preference. It does NOT imply production admission:
    use `admit_to_production` for that, which requires technical validation
    and semantic assessment. Acceptance of a candidate that lacks validation
    or assessment is recorded and flagged.
    """
    by_id = _candidate_by_id(candidate_set)
    if candidate_id not in by_id:
        raise ArenaError(f"candidate {candidate_id!r} not in set {candidate_set.id!r}")
    if not by or not rationale:
        raise ArenaError("acceptance requires a decider and a rationale")
    candidate = by_id[candidate_id]
    assessment = candidate_set.assessments.get(candidate_id)
    technically_valid = bool(candidate.technical_valid)
    assessed = bool(assessment is not None and assessment.pass_rate is not None)
    warning = ""
    if not technically_valid:
        warning += " [accepted without technical validation]"
    if not assessed:
        warning += " [accepted without semantic assessment]"
    decision = HumanDecision(
        accepted_id=candidate_id,
        rationale=rationale + warning,
        decided_by=by,
        decided_at=_now())
    candidate_set.human_decision = decision
    if technically_valid and assessed:
        advance(candidate, "human_approved")
    elif technically_valid:
        advance(candidate, "technically_valid")
    return decision
