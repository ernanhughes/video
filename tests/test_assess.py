"""VH-08R: technical assessment must fail closed, never PASS on missing evidence.

Covers: empty findings, unsupported formats, missing dependencies, corrupted
media, solid-colour and fully-transparent images, NaN arrays.
Image/NumPy-dependent cases are skipped when cv2/numpy cannot be imported
(this environment lacks a working NumPy build; the logic is unchanged).
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

from video_models.assess import REQUIRED_BY_SUFFIX, assess_file, verdict


def _cv2_available() -> bool:
    try:
        import cv2  # noqa: F401
        return True
    except Exception:
        return False


def _numpy_available() -> bool:
    try:
        import numpy  # noqa: F401
        return True
    except Exception:
        return False


# ---------------------------------------------------------------------------
# verdict: fail-closed aggregate
# ---------------------------------------------------------------------------

def test_verdict_empty_findings_is_incomplete() -> None:
    assert verdict([]) == "INCOMPLETE"


def test_verdict_no_evidence_is_never_pass() -> None:
    assert verdict([]) != "PASS"


def test_verdict_any_fail_is_fail() -> None:
    findings = [{"file": "a.png", "checks": {"exists": "PASS", "decodable": "FAIL"}}]
    assert verdict(findings) == "FAIL"


def test_verdict_all_pass_is_pass() -> None:
    findings = [{"file": "a.png", "checks": {
        "exists": "PASS", "decodable": "PASS", "non_blank": "PASS"}}]
    assert verdict(findings) == "PASS"


def test_verdict_mandatory_not_evaluated_is_incomplete() -> None:
    # decodable is mandatory for images; NOT_EVALUATED must not become PASS.
    findings = [{"file": "a.png", "checks": {
        "exists": "PASS", "decodable": "NOT_EVALUATED", "non_blank": "PASS"}}]
    assert verdict(findings) == "INCOMPLETE"


def test_verdict_optional_not_evaluated_still_pass() -> None:
    # digest_match is not in the mandatory image set; NOT_EVALUATED there is
    # reported but does not block PASS when the mandatory checks pass.
    findings = [{"file": "a.png", "checks": {
        "exists": "PASS", "decodable": "PASS", "non_blank": "PASS",
        "digest_match": "NOT_EVALUATED"}}]
    assert verdict(findings) == "PASS"


def test_verdict_finding_without_checks_is_incomplete() -> None:
    findings = [{"file": "a.png", "checks": {}}]
    assert verdict(findings) == "INCOMPLETE"


# ---------------------------------------------------------------------------
# assess_file: file-level checks
# ---------------------------------------------------------------------------

def test_assess_missing_file_fails(tmp_path: Path) -> None:
    entry = assess_file(tmp_path / "ghost.png")
    assert entry["checks"]["exists"] == "FAIL"
    assert verdict([entry]) == "FAIL"


def test_assess_unsupported_format_fails(tmp_path: Path) -> None:
    p = tmp_path / "clip.mp4"
    p.write_bytes(b"not real media")
    entry = assess_file(p)
    assert entry["checks"]["format_supported"] == "FAIL"
    assert verdict([entry]) == "FAIL"


def test_assess_image_missing_decoder_is_incomplete(tmp_path: Path,
                                                   monkeypatch: pytest.MonkeyPatch) -> None:
    # Simulate cv2 being unavailable: decodable (mandatory) -> NOT_EVALUATED.
    monkeypatch.setitem(sys.modules, "cv2", None)
    p = tmp_path / "img.png"
    p.write_bytes(b"\x89PNG\r\n\x1a\n" + b"0" * 100)
    entry = assess_file(p)
    assert entry["checks"]["decodable"] == "NOT_EVALUATED"
    assert verdict([entry]) == "INCOMPLETE"


def test_assess_npy_missing_loader_is_incomplete(tmp_path: Path,
                                                 monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setitem(sys.modules, "numpy", None)
    p = tmp_path / "depth.npy"
    p.write_bytes(b"not a numpy file")
    entry = assess_file(p)
    assert entry["checks"]["loadable"] == "NOT_EVALUATED"
    assert verdict([entry]) == "INCOMPLETE"


@pytest.mark.skipif(not _cv2_available(), reason="cv2 not importable")
def test_assess_solid_colour_image_non_blank_fails(tmp_path: Path) -> None:
    import cv2
    import numpy as np
    p = tmp_path / "solid.png"
    cv2.imwrite(str(p), np.full((32, 32, 3), (10, 20, 30), dtype="uint8"))
    entry = assess_file(p)
    assert entry["checks"]["non_blank"] == "FAIL"
    assert verdict([entry]) == "FAIL"


@pytest.mark.skipif(not _cv2_available(), reason="cv2 not importable")
def test_assess_fully_transparent_image_non_blank_fails(tmp_path: Path) -> None:
    import cv2
    import numpy as np
    p = tmp_path / "transparent.png"
    rgba = np.zeros((32, 32, 4), dtype="uint8")
    rgba[..., :3] = 128  # coloured but fully transparent
    cv2.imwrite(str(p), rgba)
    entry = assess_file(p)
    assert entry["checks"]["non_blank"] == "FAIL"
    assert verdict([entry]) == "FAIL"


@pytest.mark.skipif(not _numpy_available(), reason="numpy not importable")
def test_assess_npy_nan_fails(tmp_path: Path) -> None:
    import numpy as np
    p = tmp_path / "depth.npy"
    array = np.ones((4, 4), dtype="float32")
    array[0, 0] = float("nan")
    np.save(str(p), array)
    entry = assess_file(p)
    assert entry["checks"]["no_nan"] == "FAIL"
    assert verdict([entry]) == "FAIL"


def test_required_profile_has_image_and_npy() -> None:
    assert "decodable" in REQUIRED_BY_SUFFIX[".png"]
    assert "non_blank" in REQUIRED_BY_SUFFIX[".png"]
    assert "loadable" in REQUIRED_BY_SUFFIX[".npy"]
