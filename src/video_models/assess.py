"""VH-03 WP-J/H: technical output assessment (shared library).

Same checks as `video runs assess`, importable so candidate workflows can
reuse them without shelling out. Never semantic scores: PASS/FAIL per
measurable check, NOT_EVALUATED where unmeasurable.

Fail-closed aggregate: a finding with no executable checks, or a mandatory
check that is missing/not-evaluated, can never yield PASS. See `verdict`.
"""

from __future__ import annotations

from pathlib import Path

from video_models.receipts import sha256_file


#: Checks that must be satisfiable for an artifact of that family before the
#: aggregate verdict may be PASS. A mandatory check that is NOT_EVALUATED
#: (missing dependency, unexecuted, corrupt) makes the verdict INCOMPLETE,
#: never PASS. Checks outside these sets are reported but do not gate PASS.
REQUIRED_BY_SUFFIX: dict[str, set[str]] = {
    ".png": {"exists", "decodable", "non_blank"},
    ".jpg": {"exists", "decodable", "non_blank"},
    ".jpeg": {"exists", "decodable", "non_blank"},
    ".webp": {"exists", "decodable", "non_blank"},
    ".npy": {"exists", "loadable"},
}


def assess_file(path: Path, *, requested_dimensions: list[int] | None = None,
                expected_digest: str | None = None) -> dict:
    checks: dict[str, str] = {}
    entry: dict = {"file": path.name, "checks": checks}
    if not path.is_file():
        checks["exists"] = "FAIL"
        return entry
    checks["exists"] = "PASS"
    if expected_digest is None:
        checks["digest_match"] = "NOT_EVALUATED"
    else:
        try:
            checks["digest_match"] = "PASS" if sha256_file(path) == expected_digest else "FAIL"
        except OSError:
            checks["digest_match"] = "FAIL"
    suffix = path.suffix.lower()
    if suffix in (".png", ".jpg", ".jpeg", ".webp"):
        try:
            import cv2
        except ImportError:
            checks["decodable"] = "NOT_EVALUATED"
            return entry
        image = cv2.imread(str(path), cv2.IMREAD_UNCHANGED)
        if image is None:
            checks["decodable"] = "FAIL"
            return entry
        checks["decodable"] = "PASS"
        height, width = image.shape[0], image.shape[1]
        channels = 1 if image.ndim == 2 else image.shape[2]
        entry["dimensions"] = [width, height, channels]
        if requested_dimensions and len(requested_dimensions) == 2:
            want_w, want_h = requested_dimensions
            checks["dimensions_match"] = (
                "PASS" if (width, height) == (want_w, want_h) else "FAIL")
        checks["channels_sane"] = "PASS" if channels in (1, 3, 4) else "FAIL"
        # Non-blank means real spatial variation in at least one visible
        # channel. A solid-colour RGB image has non-zero cross-channel std
        # but zero *spatial* std per channel -> correctly FAILs here. A fully
        # transparent RGBA image (alpha all zero) has no visible content too.
        spatial_std = float(image.std(axis=(0, 1)).max()) if image.size else 0.0
        if channels == 4 and image.shape[2] == 4 and bool((image[..., 3] == 0).all()):
            checks["non_blank"] = "FAIL"
        else:
            checks["non_blank"] = "PASS" if spatial_std >= 2.0 else "FAIL"
    elif suffix == ".npy":
        try:
            import numpy as np
        except ImportError:
            checks["loadable"] = "NOT_EVALUATED"
            return entry
        try:
            array = np.load(str(path))
        except (OSError, ValueError):
            checks["loadable"] = "FAIL"
            return entry
        checks["loadable"] = "PASS"
        entry["shape"] = list(array.shape)
        entry["dtype"] = str(array.dtype)
        if np.issubdtype(array.dtype, np.floating):
            nan_frac = float(np.isnan(array).mean()) if array.size else 0.0
            checks["no_nan"] = "PASS" if nan_frac == 0.0 else "FAIL"
        else:
            checks["no_nan"] = "NOT_EVALUATED"
    else:
        # A determinable unsupported format is a FAIL, not an abstention.
        checks["format_supported"] = "FAIL"
    return entry


def verdict(findings: list[dict],
            required: dict[str, set[str]] | None = None) -> str:
    """Fail-closed aggregate verdict over per-file check findings.

    Returns:
      "FAIL"   - any check ran and failed, or a mandatory check is absent.
      "INCOMPLETE" - no findings, or a mandatory check could not be
                     evaluated (missing dependency / unexecuted / corrupt).
      "PASS"   - every mandatory check in every finding passed.

    Never returns PASS when there is no evidence or mandatory evidence is
    missing.
    """
    if required is None:
        required = REQUIRED_BY_SUFFIX
    if not findings:
        return "INCOMPLETE"
    overall = "PASS"
    for item in findings:
        checks = item.get("checks") or {}
        if not checks:
            # A finding with no checks was never executed.
            overall = "INCOMPLETE"
            continue
        suffix = Path(item.get("file", "")).suffix.lower()
        mandatory = required.get(suffix, set()) if isinstance(required, dict) \
            else set(required)
        for name, state in checks.items():
            if state == "FAIL":
                return "FAIL"
            if state == "NOT_EVALUATED" and name in mandatory:
                overall = "INCOMPLETE"
    return overall
