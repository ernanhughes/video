"""VH-04 WP-E tests: identity assessment rules (no models)."""

from __future__ import annotations

from video_harness.identity import NEAR_DUPLICATE_COSINE, assess_identity


def test_exact_duplicate_passes() -> None:
    assessment = assess_identity(
        reference_id="CHAR-001", candidate_id="x", digest_match=True,
        expected_count=1, qwen_count=1, haar_count=1)
    assert assessment.overall == "consistent"
    assert any(v.dimension == "exact_duplicate" and v.verdict == "PASS"
               for v in assessment.verdicts)


def test_count_mismatch_is_inconsistent() -> None:
    assessment = assess_identity(
        reference_id="CHAR-001", candidate_id="x",
        expected_count=1, qwen_count=2, haar_count=2)
    assert assessment.overall == "inconsistent"
    assert any(v.dimension == "character_count" and v.verdict == "FAIL"
               for v in assessment.verdicts)


def test_cosine_is_recorded_not_decided() -> None:
    assessment = assess_identity(
        reference_id="CHAR-001", candidate_id="x", clip_cosine=0.82)
    assert assessment.clip_cosine == 0.82
    assert assessment.overall == "uncertain"
    assert any(v.dimension == "appearance_similarity" and v.verdict == "UNCERTAIN"
               for v in assessment.verdicts)


def test_near_duplicate_threshold_is_explicit() -> None:
    assessment = assess_identity(
        reference_id="CHAR-001", candidate_id="x",
        clip_cosine=NEAR_DUPLICATE_COSINE)
    assert any(v.dimension == "near_duplicate" and v.verdict == "PASS"
               for v in assessment.verdicts)
    below = assess_identity(
        reference_id="CHAR-001", candidate_id="x",
        clip_cosine=NEAR_DUPLICATE_COSINE - 0.001)
    assert not any(v.dimension == "near_duplicate" for v in below.verdicts)


def test_abstention_stays_uncertain() -> None:
    assessment = assess_identity(
        reference_id="CHAR-001", candidate_id="x", expected_count=1)
    assert assessment.overall == "uncertain"
    assert any(v.verdict == "UNCERTAIN" for v in assessment.verdicts)


def test_prohibited_present_fails() -> None:
    assessment = assess_identity(
        reference_id="CHAR-001", candidate_id="x", prohibited_present=True)
    assert assessment.overall == "inconsistent"
