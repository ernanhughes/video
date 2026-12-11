"""VS-03: Vector Arena adapter and editability measurement.

Reuses the accepted ArenaStore/CandidateSet/AssessmentRecord. No competing
ranking database. Technical validity remains the first ranking key, so an
unsafe or invalid vector document cannot outrank an eligible asset.
"""

from __future__ import annotations

import hashlib
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

from video_harness.arena import (ArenaStore, AssessmentRecord,
                                 CandidateRecord, CandidateSet)
from video_harness.vector import (VectorComponentMap, VectorRevision,
                                  apply_vector_revision, sha256_text,
                                  write_svg_text)


def _sha(path: Path) -> str:
    if path.suffix.lower() in (".svg", ".json", ".txt"):
        return sha256_text(path.read_text(encoding="utf-8"))
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _group_signature(svg_text: str, group_id: str) -> str | None:
    root = ET.fromstring(svg_text)
    for node in root.iter():
        if node.get("id") == group_id:
            return ET.tostring(node, encoding="unicode")
    return None


def _ancestors(mapping: VectorComponentMap, component_id: str) -> set[str]:
    by_id = {c.id: c for c in mapping.components}
    out: set[str] = set()
    current = by_id.get(component_id)
    while current and current.parent:
        out.add(current.parent)
        current = by_id.get(current.parent)
    return out


def _descendants(mapping: VectorComponentMap, component_id: str) -> set[str]:
    by_id = {c.id: c for c in mapping.components}
    out: set[str] = set()
    for component in mapping.components:
        current = component
        while current and current.id != component_id:
            parent = by_id.get(current.parent) if current.parent else None
            if parent is None:
                break
            current = parent
        if current and current.id == component_id and component.id != component_id:
            out.add(component.id)
    return out


def measure_editability(svg_text: str, mapping: VectorComponentMap,
                        revisions: list[VectorRevision]) -> dict[str, Any]:
    """Run bounded revisions and measure locality, not just success."""
    results: list[dict[str, Any]] = []
    current = svg_text
    current_map = mapping
    overall_ok = True
    for revision in revisions:
        before = {c.id: _group_signature(current, c.group_id)
                  for c in current_map.components}
        applied = apply_vector_revision(current, current_map, revision)
        if not applied.ok:
            overall_ok = False
            results.append({
                "component": revision.component_id, "op": revision.op,
                "ok": False, "errors": applied.errors,
                "changed_components": [], "outside_changes": [],
            })
            continue
        after = {c.id: _group_signature(applied.svg, c.group_id)
                 for c in current_map.components}
        changed = [cid for cid in before if before[cid] != after.get(cid)]
        allowed = ({revision.component_id}
                   | _ancestors(current_map, revision.component_id)
                   | _descendants(current_map, revision.component_id))
        outside = [cid for cid in changed if cid not in allowed]
        if outside:
            overall_ok = False
        results.append({
            "component": revision.component_id, "op": revision.op,
            "ok": not outside, "changed_components": changed,
            "outside_changes": outside, "diff": applied.diff,
            "revised_sha256": applied.revised_sha256,
        })
        current = applied.svg
        current_map = current_map.model_copy(
            update={"source_sha256": applied.revised_sha256})
    return {
        "ok": overall_ok,
        "revision_count": len(revisions),
        "successful": sum(1 for r in results if r["ok"]),
        "outside_change_total": sum(len(r["outside_changes"]) for r in results),
        "revisions": results,
        "final_sha256": current_map.source_sha256,
    }


def add_vector_candidate(
    store: ArenaStore,
    candidate_set: CandidateSet,
    *,
    candidate_id: str,
    artifact_path: Path,
    svg_text: str,
    compiled,
    approach: str,
    requirements: list[dict[str, Any]] | None = None,
    editability: dict[str, Any] | None = None,
    model_id: str = "",
    prompt: str = "",
    render_path: str = "",
) -> CandidateRecord:
    """Record a vector candidate + structural assessment in the Shot Arena."""
    write_svg_text(Path(artifact_path), svg_text)
    required = [r for r in (requirements or []) if r.get("required", True)]
    present = [r for r in required if r.get("present")]
    coverage = (len(present) / len(required)) if required else None
    verdicts = [{
        "requirement": r.get("id", ""),
        "kind": "required",
        "verdict": "PASS" if r.get("present") else "FAIL",
        "detail": r.get("evidence", ""),
        "evidence_source": "vs03-structural",
    } for r in required]
    record = CandidateRecord(
        id=candidate_id, generator=model_id or approach,
        prompt=prompt, artifact_path=str(artifact_path),
        artifact_digest=_sha(Path(artifact_path)),
        technical_valid=bool(getattr(compiled, "ok", False)),
        technical_notes="; ".join(getattr(compiled, "diagnostics", []))[:500],
        representation="vector", approach=approach)
    candidate_set.candidates.append(record)
    candidate_set.assessments[candidate_id] = AssessmentRecord(
        candidate_id=candidate_id,
        evaluator=f"vs03:{approach}",
        observation={"metrics": getattr(compiled, "metrics", {}),
                     "render_path": render_path},
        verdicts=verdicts, pass_rate=coverage,
        representation="vector",
        vector_metrics=dict(getattr(compiled, "metrics", {}) or {}),
        editability=dict(editability or {}))
    store.save(candidate_set)
    return record
