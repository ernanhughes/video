"""VH-04 WP-E: visual identity assessment contract.

Combines independent specialist signals (CLIP cosine, Haar face geometry,
Qwen blind observation + deterministic alignment, colorimetry, digests)
into per-dimension verdicts. Rules are deliberately conservative:

- PASS requires a crisp mechanical or agreed match.
- Cosine similarity is NEVER converted into an identity probability; it is
  recorded as a measurement, used for advisory ranking, and only the
  near-duplicate extreme (>= 0.995) earns a PASS (duplicate detection, not
  identity proof).
- Abstention or missing signals yield UNCERTAIN, never a silent pass.
- Overall is "consistent" | "inconsistent" | "uncertain" — never "proven".
"""

from __future__ import annotations

from pydantic import BaseModel, Field


class IdentityVerdict(BaseModel):
    dimension: str
    verdict: str  # PASS | FAIL | UNCERTAIN
    detail: str = ""


NEAR_DUPLICATE_COSINE = 0.995


class IdentityAssessment(BaseModel):
    reference_id: str = ""
    candidate_id: str = ""
    methods: dict[str, str] = Field(default_factory=dict)
    clip_cosine: float | None = None
    verdicts: list[IdentityVerdict] = Field(default_factory=list)
    overall: str = "uncertain"
    notes: list[str] = Field(default_factory=list)


def assess_identity(
    *,
    reference_id: str,
    candidate_id: str,
    methods: dict[str, str] | None = None,
    clip_cosine: float | None = None,
    digest_match: bool = False,
    expected_count: int | None = None,
    qwen_count: int | None = None,
    haar_count: int | None = None,
    prohibited_present: bool = False,
    notes: list[str] | None = None,
) -> IdentityAssessment:
    verdicts: list[IdentityVerdict] = []
    if digest_match:
        verdicts.append(IdentityVerdict(
            dimension="exact_duplicate", verdict="PASS",
            detail="byte-identical asset"))
    if clip_cosine is not None:
        if clip_cosine >= NEAR_DUPLICATE_COSINE:
            verdicts.append(IdentityVerdict(
                dimension="near_duplicate", verdict="PASS",
                detail=f"cosine {clip_cosine:.4f} >= {NEAR_DUPLICATE_COSINE}"))
        else:
            verdicts.append(IdentityVerdict(
                dimension="appearance_similarity", verdict="UNCERTAIN",
                detail=f"cosine {clip_cosine:.4f} recorded for ranking only; "
                       "not an identity probability"))
    counts = [c for c in (qwen_count, haar_count) if c is not None]
    if expected_count is not None and counts:
        if all(c == expected_count for c in counts):
            verdicts.append(IdentityVerdict(
                dimension="character_count", verdict="PASS",
                detail=f"all reporting methods agree on {expected_count}"))
        else:
            verdicts.append(IdentityVerdict(
                dimension="character_count", verdict="FAIL",
                detail=f"expected {expected_count}, observed {counts}"))
    elif expected_count is not None:
        verdicts.append(IdentityVerdict(
            dimension="character_count", verdict="UNCERTAIN",
            detail="no method reported a count"))
    if prohibited_present:
        verdicts.append(IdentityVerdict(
            dimension="prohibited_content", verdict="FAIL",
            detail="prohibited element observed"))
    states = {v.verdict for v in verdicts}
    overall = ("inconsistent" if "FAIL" in states
               else "consistent" if verdicts and "UNCERTAIN" not in states
               else "uncertain")
    return IdentityAssessment(
        reference_id=reference_id, candidate_id=candidate_id,
        methods=methods or {}, clip_cosine=clip_cosine,
        verdicts=verdicts, overall=overall, notes=notes or [])
