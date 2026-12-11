"""VS-02N: static analysis and conservative sanitisation of rejected SVG.

The raw model output is never overwritten. This tool records unsupported
constructs, duplicates, cycles and attributes, then produces a **derived**
sanitised document for inspection. Sanitised output is not a production
asset until reviewed and validated.
"""

from __future__ import annotations

import argparse
import collections
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

from video_harness.vector import (ALLOWED_ATTRIBUTES, ALLOWED_ELEMENTS,
                                  _HREF_RE, _URL_REF_RE, _local,
                                  validate_svg_text, write_svg_text)

FALLBACK = "#8A8A8A"


def _collect_refs(root: ET.Element) -> dict[str, set[str]]:
    graph: dict[str, set[str]] = {}

    def walk(node: ET.Element, scope: str | None) -> None:
        nid = node.get("id") or scope
        if nid:
            refs = graph.setdefault(nid, set())
            for attr, value in node.attrib.items():
                refs.update(_URL_REF_RE.findall(value))
                if _local(attr) == "href":
                    match = _HREF_RE.match(value)
                    if match:
                        refs.add(match.group(1))
        for child in list(node):
            walk(child, nid)

    walk(root, None)
    return graph


def _cycles(graph: dict[str, set[str]]) -> list[list[str]]:
    found: list[list[str]] = []
    visiting: list[str] = []
    visited: set[str] = set()

    def visit(node: str) -> None:
        if node in visiting:
            found.append(visiting[visiting.index(node):] + [node])
            return
        if node in visited:
            return
        visiting.append(node)
        for ref in graph.get(node, set()):
            if ref in graph:
                visit(ref)
        visiting.pop()
        visited.add(node)

    for node in graph:
        visit(node)
    return found


def sanitize(text: str) -> tuple[str, dict]:
    report: dict = {
        "unsupported_elements": [], "unsupported_attributes": [],
        "duplicate_ids": {}, "removed_elements": [], "removed_attributes": [],
        "fallback_references": [], "cycles_before": [], "cycles_after": [],
    }
    root = ET.fromstring(text)
    ids = collections.Counter(
        node.get("id") for node in root.iter() if node.get("id"))
    duplicate_ids = {key: count for key, count in ids.items() if count > 1}
    report["duplicate_ids"] = duplicate_ids

    # Pattern fallbacks before removing pattern elements.
    pattern_ids = {node.get("id") for node in root.iter()
                   if _local(node.tag) == "pattern" and node.get("id")}
    for node in root.iter():
        for attr, value in list(node.attrib.items()):
            for ref in _URL_REF_RE.findall(value):
                if ref in pattern_ids:
                    node.set(attr, FALLBACK)
                    report["fallback_references"].append({
                        "id": node.get("id"), "attribute": _local(attr),
                        "reference": ref, "fallback": FALLBACK})

    # Remove unsupported subtrees.
    parent_map = {child: parent for parent in root.iter() for child in parent}
    for node in list(root.iter()):
        tag = _local(node.tag)
        if tag == "svg":
            continue
        if tag not in ALLOWED_ELEMENTS:
            report["unsupported_elements"].append(tag)
            parent = parent_map.get(node)
            if parent is not None:
                parent.remove(node)
                report["removed_elements"].append(tag)

    # Rename duplicate ids after the first occurrence; references keep the
    # first id (ambiguous references are not silently reassigned).
    seen: dict[str, int] = {}
    for node in root.iter():
        node_id = node.get("id")
        if not node_id:
            continue
        seen[node_id] = seen.get(node_id, 0) + 1
        if seen[node_id] > 1:
            new_id = f"{node_id}__dup{seen[node_id]}"
            while new_id in ids:
                new_id += "x"
            node.set("id", new_id)
            ids[new_id] += 1

    # Remove unsupported attributes / event handlers / external schemes.
    for node in root.iter():
        for attr, value in list(node.attrib.items()):
            local = _local(attr)
            if (local not in ALLOWED_ATTRIBUTES or local.startswith("on")
                    or re.search(r"(?i)(javascript:|data:|https?://|file:|ftp:)",
                                 value)):
                report["unsupported_attributes"].append(
                    {"tag": _local(node.tag), "id": node.get("id"),
                     "attribute": local, "value": value[:200]})
                del node.attrib[attr]

    graph = _collect_refs(root)
    report["cycles_before"] = _cycles(graph)
    if report["cycles_before"]:
        # Conservative: drop clipping/masking references that participate in
        # a cycle. No geometry is mutated.
        for node in root.iter():
            for attr in ("clip-path", "mask"):
                if attr in node.attrib:
                    del node.attrib[attr]
                    report["removed_attributes"].append(
                        {"id": node.get("id"), "attribute": attr})
    graph = _collect_refs(root)
    report["cycles_after"] = _cycles(graph)
    sanitized = ET.tostring(root, encoding="unicode")
    validation = validate_svg_text(sanitized)
    report["validation"] = validation.model_dump()
    return sanitized, report


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--svg", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--report", required=True)
    args = parser.parse_args()
    raw = Path(args.svg).read_text(encoding="utf-8")
    sanitized, report = sanitize(raw)
    report["raw_sha256"] = __import__("hashlib").sha256(
        raw.encode("utf-8")).hexdigest()
    report["sanitized_sha256"] = __import__("hashlib").sha256(
        sanitized.encode("utf-8")).hexdigest()
    report["raw_profile"] = validate_svg_text(raw).model_dump()
    write_svg_text(Path(args.out), sanitized)
    Path(args.report).write_text(json.dumps(report, indent=2) + "\n",
                                 encoding="utf-8")
    print(json.dumps({
        "validation": report["validation"]["ok"],
        "errors": report["validation"]["errors"],
        "duplicate_ids": report["duplicate_ids"],
        "unsupported_elements": report["unsupported_elements"],
        "removed_attributes": report["removed_attributes"],
        "cycles_before": report["cycles_before"],
        "cycles_after": report["cycles_after"],
    }, indent=2))
    return 0 if report["validation"]["ok"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
