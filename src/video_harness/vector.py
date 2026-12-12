"""VS-01: safe SVG asset profile, semantic components and bounded revision.

Generated or downloaded SVG is treated as untrusted input. The profile is
deliberately small: static vector shapes, groups, gradients, clip paths,
masks, local symbol references and text. Scripts, event handlers, external
references, CSS, embedded rasters, foreignObject, DTD/entities and unbounded
complexity are rejected before rendering.

The component map is an explicit, validated annotation over real SVG group
ids. Semantic labels are never invented from path geometry. Revisions are
bounded to one component scope and return a structural diff; persistence is
the caller's decision (see the production demo for staged publication).
"""

from __future__ import annotations

import hashlib
import os
import re
import shutil
import subprocess
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, Field

PROFILE_VERSION = "vs-01/0.1"
SVG_NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVG_NS)

# Static production profile. Animation is deliberately a separate extension.
ALLOWED_ELEMENTS = {
    "svg", "g", "path", "rect", "circle", "ellipse", "line", "polyline",
    "polygon", "defs", "linearGradient", "radialGradient", "stop",
    "clipPath", "mask", "use", "title", "desc", "text", "tspan",
}
FORBIDDEN_ELEMENTS = {
    "script", "foreignObject", "image", "iframe", "object", "embed",
    "style", "font", "font-face", "filter", "feImage", "audio", "video",
    "animate", "animateTransform", "animateMotion", "set",
}
ALLOWED_ATTRIBUTES = {
    "id", "transform", "d", "x", "y", "width", "height", "rx", "ry", "cx",
    "cy", "r", "points", "x1", "y1", "x2", "y2", "fill", "stroke",
    "stroke-width", "stroke-linecap", "stroke-linejoin", "stroke-miterlimit",
    "opacity", "fill-opacity", "stroke-opacity", "fill-rule", "clip-rule",
    "offset", "stop-color", "stop-opacity", "gradientUnits",
    "gradientTransform", "clip-path", "mask", "clipPathUnits", "maskUnits",
    "maskContentUnits", "viewBox", "preserveAspectRatio", "version",
    "href", "role", "aria-label", "display", "font-size", "font-family",
    "text-anchor",
}
ALLOWED_TRANSFORM_FUNCS = {"translate", "scale", "rotate"}
# External-scheme scan. Local fragment references (url(#id), href="#id") pass.
_EXTERNAL_SCHEME = re.compile(
    r"(?i)(javascript:|data:|https?://|ftp:|file:|url\s*\(\s*['\"]?(?!#))")
_ID_RE = re.compile(r"^[A-Za-z][A-Za-z0-9_.:-]*$")
_COLOR_RE = re.compile(r"^#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})$")
_URL_REF_RE = re.compile(r"url\(\s*#([A-Za-z][A-Za-z0-9_.:-]*)\s*\)")
_HREF_RE = re.compile(r"^#([A-Za-z][A-Za-z0-9_.:-]*)$")
_TRANSFORM_RE = re.compile(r"([A-Za-z]+)\s*\(([^)]*)\)")


class VectorError(RuntimeError):
    pass


class SvgValidation(BaseModel):
    ok: bool
    profile_version: str = PROFILE_VERSION
    errors: list[str] = Field(default_factory=list)
    metrics: dict[str, Any] = Field(default_factory=dict)
    ids: list[str] = Field(default_factory=list)


@dataclass
class VectorLimits:
    max_bytes: int = 2 * 1024 * 1024
    max_elements: int = 20_000
    max_paths: int = 5_000
    max_path_commands: int = 200_000
    max_depth: int = 64
    max_references: int = 10_000


def _local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _walk(root: ET.Element):
    stack = [(root, 1)]
    while stack:
        node, depth = stack.pop()
        yield node, depth
        for child in list(node):
            stack.append((child, depth + 1))


def _path_command_count(d: str) -> int:
    return sum(1 for ch in d if ch in "MmLlHhVvCcSsQqTtAaZz")


def _validate_transform(value: str) -> str | None:
    tokens = _TRANSFORM_RE.findall(value)
    reconstructed = "".join(f"{name}({args})" for name, args in tokens)
    if not tokens or re.sub(r"\s+", "", reconstructed) != re.sub(r"\s+", "", value):
        return f"malformed transform {value!r}"
    for name, args in tokens:
        if name not in ALLOWED_TRANSFORM_FUNCS:
            return f"transform function {name!r} not allowed"
        parts = [p for p in re.split(r"[,\s]+", args.strip()) if p]
        if not parts or len(parts) > 6:
            return f"invalid transform arguments {args!r}"
        try:
            [float(p) for p in parts]
        except ValueError:
            return f"non-numeric transform arguments {args!r}"
    return None


def validate_svg_text(text: str, *, limits: VectorLimits | None = None) -> SvgValidation:
    limits = limits or VectorLimits()
    errors: list[str] = []
    metrics: dict[str, Any] = {"bytes": len(text.encode("utf-8"))}
    if metrics["bytes"] > limits.max_bytes:
        return SvgValidation(ok=False, errors=[
            f"document exceeds {limits.max_bytes} bytes"], metrics=metrics)

    # DTD/entities and external processing are rejected before XML parsing.
    for needle in ("<!DOCTYPE", "<!ENTITY", "<?xml-stylesheet"):
        if needle.lower() in text.lower():
            errors.append(f"forbidden construct: {needle}")
    if errors:
        return SvgValidation(ok=False, errors=errors, metrics=metrics)

    try:
        root = ET.fromstring(text)
    except ET.ParseError as exc:
        return SvgValidation(ok=False, errors=[f"invalid XML: {exc}"],
                             metrics=metrics)
    if _local(root.tag) != "svg":
        errors.append("root element must be <svg>")
    if not root.get("viewBox"):
        errors.append("root <svg> requires viewBox")

    ids: dict[str, int] = {}
    id_elements: dict[str, ET.Element] = {}
    use_refs: list[str] = []
    url_refs: list[str] = []
    element_count = path_count = command_count = max_depth = 0
    group_count = 0
    texts = 0

    for node, depth in _walk(root):
        element_count += 1
        max_depth = max(max_depth, depth)
        tag = _local(node.tag)
        if tag in FORBIDDEN_ELEMENTS:
            errors.append(f"forbidden element <{tag}>")
        elif tag not in ALLOWED_ELEMENTS:
            errors.append(f"element <{tag}> not in safe profile")
        if tag == "g":
            group_count += 1
        if tag == "path":
            path_count += 1
            command_count += _path_command_count(node.get("d", ""))
        if tag == "text":
            texts += 1
        node_id = node.get("id")
        if node_id:
            if not _ID_RE.match(node_id):
                errors.append(f"invalid id {node_id!r}")
            elif node_id in ids:
                errors.append(f"duplicate id {node_id!r}")
            else:
                ids[node_id] = depth
                id_elements[node_id] = node
        if tag == "use":
            href = node.get("href") or node.get(
                "{http://www.w3.org/1999/xlink}href") or ""
            match = _HREF_RE.match(href)
            if not match:
                errors.append("use href must be a local #fragment")
            else:
                use_refs.append(match.group(1))
        for attr, value in node.attrib.items():
            local_attr = _local(attr)
            if local_attr.startswith("on"):
                errors.append(f"event handler attribute {local_attr!r}")
            if attr.startswith("{") and "1999/xlink" not in attr:
                errors.append(f"foreign attribute namespace {attr!r}")
            if local_attr not in ALLOWED_ATTRIBUTES:
                errors.append(f"attribute {local_attr!r} not in safe profile")
                continue
            if _EXTERNAL_SCHEME.search(value):
                errors.append(
                    f"external/executable reference in {local_attr}={value!r}")
            for ref in _URL_REF_RE.findall(value):
                url_refs.append(ref)
            if local_attr == "transform":
                problem = _validate_transform(value)
                if problem:
                    errors.append(problem)
            if local_attr == "href" and not _HREF_RE.match(value):
                errors.append(f"href must be local: {value!r}")

    metrics.update({
        "elements": element_count, "paths": path_count,
        "path_commands": command_count, "max_depth": max_depth,
        "groups": group_count, "texts": texts,
        "semantic_ids": len(ids), "use_refs": len(use_refs),
    })
    if element_count > limits.max_elements:
        errors.append(f"too many elements: {element_count}")
    if path_count > limits.max_paths:
        errors.append(f"too many paths: {path_count}")
    if command_count > limits.max_path_commands:
        errors.append(f"too many path commands: {command_count}")
    if max_depth > limits.max_depth:
        errors.append(f"nesting too deep: {max_depth}")
    for ref in set(use_refs + url_refs):
        if ref not in id_elements:
            errors.append(f"reference to missing id {ref!r}")
    if len(use_refs) + len(url_refs) > limits.max_references:
        errors.append("too many references")

    # Detect recursive local references. References inside a group belong to
    # that group's scope, so a cycle can be formed by descendant <use> nodes.
    graph: dict[str, set[str]] = {}

    def collect_refs(node: ET.Element, scope_id: str | None) -> None:
        node_id = node.get("id") or scope_id
        if node_id:
            refs = graph.setdefault(node_id, set())
            for attr, value in node.attrib.items():
                refs.update(_URL_REF_RE.findall(value))
                if _local(attr) == "href":
                    m = _HREF_RE.match(value)
                    if m:
                        refs.add(m.group(1))
        for child in list(node):
            collect_refs(child, node_id)

    collect_refs(root, None)
    visiting: set[str] = set()
    visited: set[str] = set()

    def has_cycle(node_id: str) -> bool:
        if node_id in visiting:
            return True
        if node_id in visited:
            return False
        visiting.add(node_id)
        for ref in graph.get(node_id, set()):
            if ref in graph and has_cycle(ref):
                return True
        visiting.remove(node_id)
        visited.add(node_id)
        return False

    if any(has_cycle(node_id) for node_id in graph):
        errors.append("recursive local reference detected")

    return SvgValidation(ok=not errors, errors=errors, metrics=metrics,
                         ids=sorted(ids))


def validate_svg_file(path: Path, *, limits: VectorLimits | None = None) -> SvgValidation:
    try:
        text = Path(path).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        return SvgValidation(ok=False, errors=[f"cannot read SVG: {exc}"])
    return validate_svg_text(text, limits=limits)


# ---------------------------------------------------------------------------
# Semantic component map (explicit; never inferred)
# ---------------------------------------------------------------------------

class VectorComponent(BaseModel):
    id: str = Field(min_length=1)
    group_id: str = Field(min_length=1)
    parent: str | None = None
    role: str = Field(min_length=1)
    anchors: dict[str, list[float]] = Field(default_factory=dict)
    pivot: list[float] | None = None
    bbox: list[float] | None = None  # x, y, width, height in SVG units
    allowed_transforms: list[str] = Field(default_factory=lambda: ["translate", "rotate", "scale"])
    palette_roles: list[str] = Field(default_factory=list)
    visible: bool = True


class VectorComponentMap(BaseModel):
    schema_version: str = "0.1"
    asset_id: str = Field(min_length=1)
    version: str = Field(default="v1", min_length=1)
    source_sha256: str = Field(min_length=64, max_length=64)
    components: list[VectorComponent] = Field(min_length=1)


class ComponentValidation(BaseModel):
    ok: bool
    errors: list[str] = Field(default_factory=list)
    component_ids: list[str] = Field(default_factory=list)


def validate_component_map(svg_text: str, mapping: VectorComponentMap,
                           *, limits: VectorLimits | None = None) -> ComponentValidation:
    svg = validate_svg_text(svg_text, limits=limits)
    errors = list(svg.errors)
    digest = hashlib.sha256(svg_text.encode("utf-8")).hexdigest()
    if digest != mapping.source_sha256:
        errors.append("component map source digest does not match SVG")
    by_group: dict[str, str] = {}
    by_id: dict[str, VectorComponent] = {}
    for component in mapping.components:
        if not _ID_RE.match(component.id):
            errors.append(f"invalid component id {component.id!r}")
        if not _ID_RE.match(component.group_id):
            errors.append(f"invalid component group id {component.group_id!r}")
        if component.id in by_id:
            errors.append(f"duplicate component id {component.id!r}")
        by_id[component.id] = component
        if component.group_id not in svg.ids:
            errors.append(
                f"component {component.id!r} group {component.group_id!r} "
                "not found in SVG")
        if component.group_id in by_group:
            errors.append(f"group {component.group_id!r} reused by "
                          f"{by_group[component.group_id]!r} and {component.id!r}")
        by_group[component.group_id] = component.id
        if not set(component.allowed_transforms) <= ALLOWED_TRANSFORM_FUNCS:
            errors.append(f"component {component.id!r} allows unsupported transform")
        if component.bbox:
            x, y, w, h = component.bbox
            if w <= 0 or h <= 0:
                errors.append(f"component {component.id!r} has invalid bbox")
            for name, point in component.anchors.items():
                if len(point) < 2:
                    errors.append(f"anchor {name!r} needs 2 components")
                elif not (x <= point[0] <= x + w and y <= point[1] <= y + h):
                    errors.append(
                        f"anchor {name!r} outside component {component.id!r} bbox")
    for component in mapping.components:
        if component.parent and component.parent not in by_id:
            errors.append(f"component {component.id!r} parent "
                          f"{component.parent!r} not found")
    # Parent cycle check.
    def parent_cycle(cid: str) -> bool:
        seen: set[str] = set()
        current = cid
        while current in by_id:
            if current in seen:
                return True
            seen.add(current)
            parent = by_id[current].parent
            if not parent:
                return False
            current = parent
        return False

    if any(parent_cycle(cid) for cid in by_id):
        errors.append("component parent cycle detected")
    return ComponentValidation(ok=not errors, errors=errors,
                               component_ids=sorted(by_id))


# ---------------------------------------------------------------------------
# Bounded revision
# ---------------------------------------------------------------------------

class VectorRevision(BaseModel):
    version: str = "0.1"
    asset_id: str = Field(min_length=1)
    component_id: str = Field(min_length=1)
    op: Literal["recolour", "transform", "visibility", "update_text",
                "set_text_layout"]
    params: dict[str, Any] = Field(default_factory=dict)
    rationale: str = ""


class RevisionResult(BaseModel):
    ok: bool
    svg: str = ""
    errors: list[str] = Field(default_factory=list)
    diff: list[dict[str, Any]] = Field(default_factory=list)
    original_sha256: str = ""
    revised_sha256: str = ""


def _group_for(mapping: VectorComponentMap, component_id: str) -> VectorComponent:
    for component in mapping.components:
        if component.id == component_id:
            return component
    raise VectorError(f"unknown component {component_id!r}")


def apply_vector_revision(svg_text: str, mapping: VectorComponentMap,
                          revision: VectorRevision) -> RevisionResult:
    validation = validate_component_map(svg_text, mapping)
    if not validation.ok:
        return RevisionResult(ok=False, errors=validation.errors,
                              original_sha256=hashlib.sha256(
                                  svg_text.encode()).hexdigest())
    component = _group_for(mapping, revision.component_id)
    root = ET.fromstring(svg_text)
    target = None
    for node, _depth in _walk(root):
        if node.get("id") == component.group_id:
            target = node
            break
    if target is None:
        return RevisionResult(ok=False, errors=["component group not found"],
                              original_sha256=hashlib.sha256(
                                  svg_text.encode()).hexdigest())
    diff: list[dict[str, Any]] = []
    errors: list[str] = []

    def record(node: ET.Element, attr: str, before: str | None,
               after: str | None) -> None:
        diff.append({"element": node.get("id") or _local(node.tag),
                     "attribute": attr, "before": before, "after": after})

    if revision.op == "recolour":
        color = str(revision.params.get("color", ""))
        attribute = str(revision.params.get("attribute", "fill"))
        if not _COLOR_RE.match(color):
            errors.append(f"invalid colour {color!r}")
        if attribute not in ("fill", "stroke", "stop-color"):
            errors.append(f"recolour attribute {attribute!r} not allowed")
        if not errors:
            for node, _depth in _walk(target):
                if node is target:
                    continue
                if node.get(attribute):
                    before = node.get(attribute)
                    if before in ("none", "transparent"):
                        continue
                    node.set(attribute, color)
                    record(node, attribute, before, color)
                if node.get("style"):
                    errors.append("style attribute is not allowed")
    elif revision.op == "transform":
        transform = str(revision.params.get("transform", ""))
        problem = _validate_transform(transform)
        if problem:
            errors.append(problem)
        else:
            funcs = {name for name, _args in _TRANSFORM_RE.findall(transform)}
            unsupported = funcs - set(component.allowed_transforms)
            if unsupported:
                errors.append(f"component disallows transforms {sorted(unsupported)}")
            else:
                before = target.get("transform")
                target.set("transform", transform)
                record(target, "transform", before, transform)
    elif revision.op == "visibility":
        visible = bool(revision.params.get("visible", True))
        before = target.get("display")
        target.set("display", "inline" if visible else "none")
        record(target, "display", before,
               "inline" if visible else "none")
    elif revision.op == "update_text":
        element_id = str(revision.params.get("element_id", ""))
        text_value = str(revision.params.get("text", ""))
        if not element_id or not text_value:
            errors.append("update_text needs element_id and text")
        else:
            found = None
            for node, _depth in _walk(target):
                if node.get("id") == element_id:
                    found = node
                    break
            if found is None:
                errors.append(f"text element {element_id!r} not in component")
            elif _local(found.tag) != "text":
                errors.append(f"element {element_id!r} is not <text>")
            else:
                before = found.text
                found.text = text_value
                record(found, "text", before, text_value)
    elif revision.op == "set_text_layout":
        element_id = str(revision.params.get("element_id", ""))
        found = None
        for node, _depth in _walk(target):
            if node.get("id") == element_id:
                found = node
                break
        if found is None:
            errors.append(f"text element {element_id!r} not in component")
        elif _local(found.tag) != "text":
            errors.append(f"element {element_id!r} is not <text>")
        else:
            for key in ("x", "y", "font_size"):
                if key in revision.params:
                    value = revision.params[key]
                    try:
                        number = float(value)
                    except (TypeError, ValueError):
                        errors.append(f"{key} must be numeric")
                        continue
                    attribute = "font-size" if key == "font_size" else key
                    before = found.get(attribute)
                    found.set(attribute, f"{number:g}")
                    record(found, attribute, before, f"{number:g}")
            if "text_anchor" in revision.params:
                anchor = str(revision.params["text_anchor"])
                if anchor not in ("start", "middle", "end"):
                    errors.append("text_anchor must be start/middle/end")
                else:
                    before = found.get("text-anchor")
                    found.set("text-anchor", anchor)
                    record(found, "text-anchor", before, anchor)
    else:
        errors.append(f"unsupported revision op {revision.op!r}")

    if errors:
        return RevisionResult(ok=False, errors=errors,
                              original_sha256=hashlib.sha256(
                                  svg_text.encode()).hexdigest())
    revised = ET.tostring(root, encoding="unicode")
    revised_validation = validate_svg_text(revised)
    if not revised_validation.ok:
        return RevisionResult(ok=False, errors=revised_validation.errors,
                              original_sha256=hashlib.sha256(
                                  svg_text.encode()).hexdigest())
    return RevisionResult(
        ok=True, svg=revised, diff=diff,
        original_sha256=hashlib.sha256(svg_text.encode()).hexdigest(),
        revised_sha256=hashlib.sha256(revised.encode()).hexdigest())


# ---------------------------------------------------------------------------
# Safe raster preview (isolated subprocess, containment, timeout)
# ---------------------------------------------------------------------------

class VectorRenderError(RuntimeError):
    pass


def find_rsvg(explicit: str | None = None) -> Path:
    candidates = [explicit,
                  os.environ.get("VIDEO_RSVG_PATH"),
                  r"D:\tools\rsvg-convert.exe",
                  shutil.which("rsvg-convert")]
    for candidate in candidates:
        if candidate and Path(candidate).is_file():
            return Path(candidate)
    raise VectorRenderError(
        "rsvg-convert not found; set VIDEO_RSVG_PATH or install rsvg-convert")


def render_svg(svg_path: Path, png_path: Path, *,
               size: int | tuple[int, int] | None = None,
               timeout_s: float = 20.0, rsvg: str | None = None,
               limits: VectorLimits | None = None) -> Path:
    svg_path = Path(svg_path).resolve()
    png_path = Path(png_path).resolve()
    validation = validate_svg_file(svg_path, limits=limits)
    if not validation.ok:
        raise VectorRenderError("unsafe/invalid SVG: "
                                + "; ".join(validation.errors))
    png_path.parent.mkdir(parents=True, exist_ok=True)
    binary = find_rsvg(rsvg)
    try:
        completed = subprocess.run(
            [str(binary), str(svg_path), "-o", str(png_path)],
            capture_output=True, text=True, timeout=timeout_s, check=False)
    except subprocess.TimeoutExpired as exc:
        raise VectorRenderError(
            f"SVG render timed out after {timeout_s:g}s") from exc
    if completed.returncode != 0 or not png_path.is_file() \
            or png_path.stat().st_size == 0:
        raise VectorRenderError(
            f"SVG render failed: {(completed.stderr or completed.stdout or '')[-300:]}")
    if size is not None:
        from PIL import Image
        target = (size, size) if isinstance(size, int) else size
        with Image.open(png_path) as image:
            resized = image.convert("RGBA").resize(
                target, Image.LANCZOS)
            resized.save(png_path)
    return png_path


def sha256_text(text: str) -> str:
    # Canonical text digest: Git checkout may translate line endings on
    # Windows, so normalize CRLF/CR to LF before hashing.
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


def write_svg_text(path: Path, text: str) -> Path:
    """Write exact UTF-8 bytes (no newline translation) and return the path."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="")
    return path
