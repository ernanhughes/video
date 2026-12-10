"""VH-03 WP-J/H: technical output assessment (shared library).

Same checks as `video runs assess`, importable so candidate workflows can
reuse them without shelling out. Never semantic scores: PASS/FAIL per
measurable check, NOT_EVALUATED where unmeasurable.
"""

from __future__ import annotations

from pathlib import Path

from video_models.receipts import sha256_file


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
        checks["non_blank"] = "PASS" if float(image.std()) >= 2.0 else "FAIL"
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
        checks["format_supported"] = "NOT_EVALUATED"
    return entry


def verdict(findings: list[dict]) -> str:
    return "FAIL" if any("FAIL" in item["checks"].values() for item in findings) else "PASS"
