"""VS-03: closed graphical construction operations compiled to safe SVG.

A model may propose a short typed operation sequence; software compiles it
into the accepted VS-01 safe SVG profile and an explicit component map.
There is no eval, no arbitrary Python/JS, no filesystem or network access.
Invalid or unknown operations are rejected, never silently repaired.
"""

from __future__ import annotations

import hashlib
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, Field

from video_harness.vector import (SVG_NS, VectorComponent, VectorComponentMap,
                                  _ID_RE, _validate_transform, sha256_text,
                                  validate_component_map, validate_svg_text)

OPERATION_VERSION = "vs03-ops/0.1"
_COLOR_RE = re.compile(r"^(#[0-9a-fA-F]{3,8}|none)$")
_PRIMITIVES = {"add_rect", "add_circle", "add_ellipse", "add_path", "add_text"}
_FIELDS: dict[str, set[str]] = {
    "create_group": {"id", "parent", "role"},
    "add_rect": {"id", "group", "x", "y", "width", "height", "fill", "rx", "stroke", "stroke_width"},
    "add_circle": {"id", "group", "cx", "cy", "r", "fill", "stroke", "stroke_width"},
    "add_ellipse": {"id", "group", "cx", "cy", "rx", "ry", "fill", "stroke", "stroke_width"},
    "add_path": {"id", "group", "d", "fill", "stroke", "stroke_width"},
    "add_text": {"id", "group", "x", "y", "text", "font_size", "fill", "anchor"},
    "set_fill": {"target", "color"},
    "set_stroke": {"target", "color"},
    "set_transform": {"target", "transform"},
    "set_visibility": {"target", "visible"},
    "set_text": {"target", "text"},
    "set_anchor": {"component", "name", "x", "y"},
}


class GraphicalOperation(BaseModel):
    version: str = OPERATION_VERSION
    op: str = Field(min_length=1)
    params: dict[str, Any] = Field(default_factory=dict)


class CompiledVectorAsset(BaseModel):
    ok: bool
    svg: str = ""
    source_sha256: str = ""
    component_map: VectorComponentMap | None = None
    component_map_json: str = ""
    diagnostics: list[str] = Field(default_factory=list)
    metrics: dict[str, Any] = Field(default_factory=dict)


def _require(params: dict[str, Any], field: str, errors: list[str]) -> Any:
    if field not in params:
        errors.append(f"missing field {field!r}")
        return None
    return params[field]


def _check_color(value: Any, field: str, errors: list[str]) -> None:
    if not isinstance(value, str) or not _COLOR_RE.match(value):
        errors.append(f"invalid {field} {value!r}")


def _num(value: Any, field: str, errors: list[str]) -> float | None:
    try:
        return float(value)
    except (TypeError, ValueError):
        errors.append(f"{field} must be numeric")
        return None


def _validate_operation(op: GraphicalOperation, errors: list[str]) -> None:
    if op.version != OPERATION_VERSION:
        errors.append(f"unsupported operation version {op.version!r}")
    if op.op not in _FIELDS:
        errors.append(f"unknown operation {op.op!r}")
        return
    extra = set(op.params) - _FIELDS[op.op]
    if extra:
        errors.append(f"{op.op}: unexpected fields {sorted(extra)}")
    for required in _FIELDS[op.op]:
        if required not in op.params and required not in (
                "parent", "role", "rx", "stroke", "stroke_width", "anchor"):
            errors.append(f"{op.op}: missing field {required!r}")


def compile_operations(operations: list[GraphicalOperation], *,
                       asset_id: str, width: int = 640, height: int = 640,
                       title: str = "VS-03 generated asset") -> CompiledVectorAsset:
    errors: list[str] = []
    if not re.match(r"^[A-Za-z][A-Za-z0-9_.:-]*$", asset_id):
        errors.append("invalid asset id")
    if width <= 0 or height <= 0:
        errors.append("canvas dimensions must be positive")
    if not operations:
        errors.append("operation list is empty")
    for index, op in enumerate(operations):
        before = len(errors)
        _validate_operation(op, errors)
        if len(errors) > before:
            errors[-1] = f"op[{index}]: {errors[-1]}"
    if errors:
        return CompiledVectorAsset(ok=False, diagnostics=errors)

    root = ET.Element(f"{{{SVG_NS}}}svg", {
        "width": str(width), "height": str(height),
        "viewBox": f"0 0 {width} {height}"})
    ET.SubElement(root, f"{{{SVG_NS}}}title").text = title
    groups: dict[str, ET.Element] = {}
    elements: dict[str, ET.Element] = {}
    group_roles: dict[str, str] = {}
    group_parents: dict[str, str | None] = {}
    anchors: dict[str, dict[str, list[float]]] = {}

    def target_element(target: Any, index: int) -> ET.Element | None:
        if not isinstance(target, str) or target not in elements:
            errors.append(f"op[{index}]: unknown target {target!r}")
            return None
        return elements[target]

    for index, op in enumerate(operations):
        p = op.params
        if op.op == "create_group":
            gid = _require(p, "id", errors)
            if not isinstance(gid, str) or not _ID_RE.match(gid):
                errors.append(f"op[{index}]: invalid group id")
                continue
            if gid in groups:
                errors.append(f"op[{index}]: duplicate group {gid!r}")
                continue
            parent = p.get("parent")
            if parent is not None and parent not in groups:
                errors.append(f"op[{index}]: unknown parent {parent!r}")
                continue
            group = ET.SubElement(
                groups[parent] if parent else root, f"{{{SVG_NS}}}g", {"id": gid})
            groups[gid] = group
            elements[gid] = group
            group_roles[gid] = str(p.get("role") or gid)
            group_parents[gid] = parent
        elif op.op in _PRIMITIVES:
            gid = p.get("group")
            if gid not in groups:
                errors.append(f"op[{index}]: unknown group {gid!r}")
                continue
            eid = _require(p, "id", errors)
            if not isinstance(eid, str) or not _ID_RE.match(eid):
                errors.append(f"op[{index}]: invalid element id")
                continue
            if eid in elements:
                errors.append(f"op[{index}]: duplicate element {eid!r}")
                continue
            tag = {"add_rect": "rect", "add_circle": "circle",
                   "add_ellipse": "ellipse", "add_path": "path",
                   "add_text": "text"}[op.op]
            attrs: dict[str, str] = {"id": eid}
            if op.op == "add_rect":
                attrs.update(x=str(_num(p.get("x", 0), "x", errors)),
                             y=str(_num(p.get("y", 0), "y", errors)),
                             width=str(_num(p.get("width"), "width", errors)),
                             height=str(_num(p.get("height"), "height", errors)))
                if "rx" in p:
                    attrs["rx"] = str(_num(p["rx"], "rx", errors))
            elif op.op == "add_circle":
                attrs.update(cx=str(_num(p.get("cx", 0), "cx", errors)),
                             cy=str(_num(p.get("cy", 0), "cy", errors)),
                             r=str(_num(p.get("r"), "r", errors)))
            elif op.op == "add_ellipse":
                attrs.update(cx=str(_num(p.get("cx", 0), "cx", errors)),
                             cy=str(_num(p.get("cy", 0), "cy", errors)),
                             rx=str(_num(p.get("rx"), "rx", errors)),
                             ry=str(_num(p.get("ry"), "ry", errors)))
            elif op.op == "add_path":
                d = p.get("d")
                if not isinstance(d, str) or not d:
                    errors.append(f"op[{index}]: path d required")
                else:
                    attrs["d"] = d
            elif op.op == "add_text":
                attrs.update(x=str(_num(p.get("x", 0), "x", errors)),
                             y=str(_num(p.get("y", 0), "y", errors)),
                             **{"text-anchor": str(p.get("anchor", "middle"))})
                attrs["font-size"] = str(_num(p.get("font_size", 24),
                                               "font_size", errors))
            fill = p.get("fill", "none")
            _check_color(fill, "fill", errors)
            attrs["fill"] = str(fill)
            if "stroke" in p:
                _check_color(p["stroke"], "stroke", errors)
                attrs["stroke"] = str(p["stroke"])
                attrs["stroke-width"] = str(_num(
                    p.get("stroke_width", 2), "stroke_width", errors))
            element = ET.SubElement(groups[gid], f"{{{SVG_NS}}}{tag}", attrs)
            if op.op == "add_text":
                element.text = str(p.get("text", ""))
            elements[eid] = element
        elif op.op in ("set_fill", "set_stroke"):
            element = target_element(p.get("target"), index)
            if element is None:
                continue
            color = p.get("color")
            _check_color(color, "color", errors)
            element.set("fill" if op.op == "set_fill" else "stroke", str(color))
        elif op.op == "set_transform":
            element = target_element(p.get("target"), index)
            if element is None:
                continue
            transform = str(p.get("transform", ""))
            problem = _validate_transform(transform)
            if problem:
                errors.append(f"op[{index}]: {problem}")
            else:
                element.set("transform", transform)
        elif op.op == "set_visibility":
            element = target_element(p.get("target"), index)
            if element is None:
                continue
            visible = p.get("visible", True)
            if not isinstance(visible, bool):
                errors.append(f"op[{index}]: visible must be boolean")
            else:
                element.set("display", "inline" if visible else "none")
        elif op.op == "set_text":
            element = target_element(p.get("target"), index)
            if element is None:
                continue
            if element.tag.rsplit("}", 1)[-1] != "text":
                errors.append(f"op[{index}]: target is not <text>")
                continue
            text = p.get("text")
            if not isinstance(text, str) or not text:
                errors.append(f"op[{index}]: text required")
            else:
                element.text = text
        elif op.op == "set_anchor":
            component = p.get("component")
            if component not in group_roles:
                errors.append(f"op[{index}]: unknown component {component!r}")
                continue
            name = p.get("name")
            if not isinstance(name, str) or not name:
                errors.append(f"op[{index}]: anchor name required")
                continue
            x = _num(p.get("x"), "x", errors)
            y = _num(p.get("y"), "y", errors)
            if x is not None and y is not None:
                anchors.setdefault(component, {})[name] = [x, y]

    if errors:
        return CompiledVectorAsset(ok=False, diagnostics=errors)

    svg = ET.tostring(root, encoding="unicode")
    profile = validate_svg_text(svg)
    if not profile.ok:
        return CompiledVectorAsset(ok=False, diagnostics=profile.errors,
                                   metrics=profile.metrics)
    components = [
        VectorComponent(id=gid, group_id=gid, parent=group_parents[gid],
                        role=role, anchors=anchors.get(gid, {}))
        for gid, role in group_roles.items()
    ]
    mapping = VectorComponentMap(
        asset_id=asset_id, version="v1", source_sha256=sha256_text(svg),
        components=components)
    component_validation = validate_component_map(svg, mapping)
    if not component_validation.ok:
        return CompiledVectorAsset(ok=False, diagnostics=component_validation.errors,
                                   svg=svg, metrics=profile.metrics)
    return CompiledVectorAsset(
        ok=True, svg=svg, source_sha256=sha256_text(svg),
        component_map=mapping,
        component_map_json=mapping.model_dump_json(indent=2) + "\n",
        metrics=profile.metrics)


def operation_result_json(compiled: CompiledVectorAsset) -> str:
    return compiled.model_dump_json(indent=2) + "\n"
