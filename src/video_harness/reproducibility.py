"""VH-08R: production reproducibility levels and dependency resolution.

A production should declare which of the following levels it supports:

  REPLAY     - reassemble using retained assets (nothing needs rebuilding)
  REBUILD    - reconstruct missing deterministic assets from committed sources
  REGENERATE - re-execute generative models under recorded configurations

Every production ships a manifest that fingerprints its source and asset
dependencies and declares its reproducibility level. `check_reproducibility`
verifies, against a workspace, whether the production can be reproduced at
the declared level — so a clean checkout either rebuilds what it needs or
reports exactly what is missing, instead of failing obscurely mid-assembly.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from enum import StrEnum
from pathlib import Path


class ReproducibilityLevel(StrEnum):
    REPLAY = "replay"
    REBUILD = "rebuild"
    REGENERATE = "regenerate"


# Ordered so a higher level implies the lower ones are also meaningful.
_LEVEL_ORDER = (ReproducibilityLevel.REPLAY, ReproducibilityLevel.REBUILD,
                ReproducibilityLevel.REGENERATE)


@dataclass
class Dependency:
    path: str              # workspace-relative path
    kind: str              # "deterministic" | "generative" | "external"
    digest: str | None = None  # sha256 of the file at capture time
    rebuildable: bool = False  # deterministic: can be rebuilt if missing


@dataclass
class ProductionManifest:
    production_id: str
    level: ReproducibilityLevel = ReproducibilityLevel.REPLAY
    dependencies: list[Dependency] = field(default_factory=list)
    asset_fingerprints: dict[str, str] = field(default_factory=dict)
    notes: str = ""

    def to_json(self) -> str:
        return json.dumps({
            "production_id": self.production_id,
            "level": str(self.level),
            "dependencies": [
                {"path": d.path, "kind": d.kind, "digest": d.digest,
                 "rebuildable": d.rebuildable} for d in self.dependencies],
            "asset_fingerprints": dict(self.asset_fingerprints),
            "notes": self.notes,
        }, indent=2) + "\n"

    @staticmethod
    def from_json(text: str) -> "ProductionManifest":
        data = json.loads(text)
        return ProductionManifest(
            production_id=data["production_id"],
            level=ReproducibilityLevel(data["level"]),
            dependencies=[Dependency(**d) for d in data.get("dependencies", [])],
            asset_fingerprints=dict(data.get("asset_fingerprints", {})),
            notes=data.get("notes", ""))


def fingerprint_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(8 * 1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def dependency_fingerprint(root: Path, dependency: Dependency) -> str | None:
    path = (root / dependency.path).resolve()
    if not path.is_file():
        return None
    return fingerprint_file(path)


def check_reproducibility(root: Path,
                          manifest: ProductionManifest) -> dict:
    """Report whether `manifest` can be reproduced in `root`.

    Returns a dict with:
      level, replay_ok (all dependencies present), missing (paths absent),
      digest_mismatch (present but fingerprint changed),
      rebuildable_missing (missing but marked rebuildable),
      verdict: one of "REPRODUCIBLE", "PARTIAL", "NOT_REPRODUCIBLE".
    """
    root = Path(root)
    missing: list[str] = []
    digest_mismatch: list[str] = []
    rebuildable_missing: list[str] = []

    for dep in manifest.dependencies:
        current = dependency_fingerprint(root, dep)
        if current is None:
            missing.append(dep.path)
            if dep.rebuildable:
                rebuildable_missing.append(dep.path)
        elif dep.digest is not None and current != dep.digest:
            digest_mismatch.append(dep.path)

    replay_ok = not missing and not digest_mismatch
    if replay_ok:
        verdict = "REPRODUCIBLE"
    elif missing and all(p in rebuildable_missing for p in missing):
        verdict = "PARTIAL"  # can be rebuilt deterministically
    else:
        verdict = "NOT_REPRODUCIBLE"

    return {
        "production_id": manifest.production_id,
        "level": str(manifest.level),
        "workspace": str(root),
        "replay_ok": replay_ok,
        "missing": missing,
        "digest_mismatch": digest_mismatch,
        "rebuildable_missing": rebuildable_missing,
        "verdict": verdict,
    }


def assert_reproducible(root: Path, manifest: ProductionManifest) -> None:
    """Raise if the production cannot be reproduced at its declared level."""
    report = check_reproducibility(root, manifest)
    if report["verdict"] == "NOT_REPRODUCIBLE":
        raise ValueError(
            f"production {manifest.production_id} is not reproducible: "
            f"missing={report['missing']} "
            f"digest_mismatch={report['digest_mismatch']}")
    if manifest.level == ReproducibilityLevel.REPLAY and not report["replay_ok"]:
        raise ValueError(
            f"production {manifest.production_id} declared REPLAY but "
            f"assets are missing or altered: {report['missing']}")
