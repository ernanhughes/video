"""VS-01: safe SVG profile, components and bounded revision tests."""

from __future__ import annotations

import hashlib
import subprocess
from pathlib import Path

import pytest

from video_harness.vector import (
    VectorComponent,
    VectorComponentMap,
    VectorError,
    VectorLimits,
    VectorRenderError,
    VectorRevision,
    apply_vector_revision,
    find_rsvg,
    render_svg,
    sha256_text,
    validate_component_map,
    validate_svg_text,
    write_svg_text,
)
from video_runtime.library import AssetEntry, AssetKind

CHARACTER_SVG = """<svg xmlns="http://www.w3.org/2000/svg" width="200" height="300" viewBox="0 0 200 300">
  <title>Vector test character</title>
  <g id="character">
    <g id="torso"><path id="torso-shape" d="M70 120 L130 120 L140 220 L60 220 Z" fill="#78965B" stroke="#33411F"/></g>
    <g id="costume"><path id="coat" d="M62 125 L138 125 L148 225 L52 225 Z" fill="#4E6339" stroke="#33411F"/></g>
    <g id="head"><circle id="face" cx="100" cy="80" r="34" fill="#E8D2BE" stroke="#33411F"/></g>
    <g id="hair"><path id="hair-shape" d="M66 78 Q68 38 100 36 Q132 38 134 78 Q120 58 100 56 Q80 58 66 78 Z" fill="#3A2E28"/></g>
    <g id="arm-left"><path id="arm-l" d="M68 132 L40 190" stroke="#78965B" stroke-width="16" fill="none"/></g>
    <g id="arm-right"><path id="arm-r" d="M132 132 L160 190" stroke="#78965B" stroke-width="16" fill="none"/></g>
    <g id="leg-left"><path id="leg-l" d="M85 220 L78 282" stroke="#3F3A2F" stroke-width="20"/></g>
    <g id="leg-right"><path id="leg-r" d="M115 220 L122 282" stroke="#3F3A2F" stroke-width="20"/></g>
    <g id="emblem"><circle id="emblem-disc" cx="100" cy="150" r="12" fill="#D8C84A" stroke="#6B5B2A"/></g>
    <text id="name-label" x="100" y="292" text-anchor="middle" font-size="12">AVERY</text>
  </g>
</svg>
"""


def _component(component_id: str, group: str, role: str, **kwargs) -> VectorComponent:
    payload = {"id": component_id, "group_id": group, "role": role,
               "parent": "character" if component_id != "character" else None,
               "bbox": [10, 20, 180, 280] if component_id == "character"
               else [40, 60, 120, 160],
               "anchors": {"center": [100, 150]}}
    payload.update(kwargs)
    return VectorComponent.model_validate(payload)


def _mapping(svg_text: str = CHARACTER_SVG) -> VectorComponentMap:
    return VectorComponentMap(
        asset_id="CHAR-VS01", version="v1", source_sha256=sha256_text(svg_text),
        components=[
            _component("character", "character", "character-root"),
            _component("torso", "torso", "torso"),
            _component("costume", "costume", "costume"),
            _component("head", "head", "head"),
            _component("hair", "hair", "hair"),
            _component("arm-left", "arm-left", "arm"),
            _component("arm-right", "arm-right", "arm"),
            _component("leg-left", "leg-left", "leg"),
            _component("leg-right", "leg-right", "leg"),
            _component("emblem", "emblem", "emblem"),
            _component("label", "name-label", "text"),
        ])


def _revision(**overrides) -> VectorRevision:
    payload = {"asset_id": "CHAR-VS01", "component_id": "costume",
               "op": "recolour",
               "params": {"color": "#B45450", "attribute": "fill"},
               "rationale": "costume change"}
    payload.update(overrides)
    return VectorRevision.model_validate(payload)


# ---------------------------------------------------------------------------
# Safe profile
# ---------------------------------------------------------------------------

def test_valid_svg_accepted_with_metrics() -> None:
    result = validate_svg_text(CHARACTER_SVG)
    assert result.ok, result.errors
    assert result.metrics["paths"] >= 4
    assert result.metrics["groups"] >= 10
    assert "costume" in result.ids


@pytest.mark.parametrize("payload,needle", [
    (CHARACTER_SVG.replace("</svg>", "<script>alert(1)</script></svg>"),
     "forbidden element"),
    (CHARACTER_SVG.replace("<g id=\"head\">", "<g id=\"head\" onload=\"x()\">"),
     "event handler"),
    (CHARACTER_SVG.replace("</svg>", "<image href=\"https://evil/x.png\"/></svg>"),
     "forbidden element"),
    (CHARACTER_SVG.replace("</svg>", "<foreignObject/></svg>"), "forbidden element"),
    (CHARACTER_SVG.replace("</svg>", "<style>*{}</style></svg>"), "forbidden element"),
    (CHARACTER_SVG.replace("</svg>", "<g href=\"https://evil\"/></svg>"),
     "external/executable reference"),
    ("<!DOCTYPE svg [<!ENTITY x SYSTEM 'file:///etc/passwd'>]>" + CHARACTER_SVG,
     "forbidden construct"),
])
def test_forbidden_constructs_rejected(payload: str, needle: str) -> None:
    result = validate_svg_text(payload)
    assert not result.ok
    assert any(needle in error for error in result.errors), result.errors


def test_path_traversal_and_external_urls_rejected() -> None:
    traversal = CHARACTER_SVG.replace("</svg>",
                                      '<use href="../outside.svg#head"/></svg>')
    result = validate_svg_text(traversal)
    assert not result.ok
    assert any("local" in error or "external" in error for error in result.errors)
    external_fill = CHARACTER_SVG.replace(
        'fill="#78965B"', 'fill="url(http://evil/x)"')
    result = validate_svg_text(external_fill)
    assert not result.ok
    assert any("external/executable" in error for error in result.errors)


def test_invalid_component_id_rejected() -> None:
    bad = _mapping()
    bad.components[1].id = "bad id"
    result = validate_component_map(CHARACTER_SVG, bad)
    assert not result.ok
    assert any("invalid component id" in error for error in result.errors)


def test_malformed_transform_rejected() -> None:
    payload = CHARACTER_SVG.replace(
        '<g id="arm-left">', '<g id="arm-left" transform="skewX(12)">')
    result = validate_svg_text(payload)
    assert not result.ok
    assert any("not allowed" in error for error in result.errors)


def test_duplicate_ids_and_missing_references_rejected() -> None:
    duplicate = CHARACTER_SVG.replace('id="hair"', 'id="head"')
    result = validate_svg_text(duplicate)
    assert not result.ok
    assert any("duplicate id" in error for error in result.errors)
    missing = CHARACTER_SVG.replace("</svg>", '<use href="#ghost"/></svg>')
    result = validate_svg_text(missing)
    assert not result.ok
    assert any("missing id" in error for error in result.errors)


def test_recursive_reference_rejected() -> None:
    payload = CHARACTER_SVG.replace(
        "</svg>", '<g id="a"><use href="#b"/></g><g id="b"><use href="#a"/></g></svg>')
    result = validate_svg_text(payload)
    assert not result.ok
    assert any("recursive" in error for error in result.errors)


def test_resource_limits_enforced() -> None:
    result = validate_svg_text(CHARACTER_SVG, limits=VectorLimits(max_elements=5))
    assert not result.ok
    assert any("too many elements" in error for error in result.errors)
    result = validate_svg_text(CHARACTER_SVG, limits=VectorLimits(max_paths=2))
    assert not result.ok
    assert any("too many paths" in error for error in result.errors)
    result = validate_svg_text(CHARACTER_SVG, limits=VectorLimits(max_depth=2))
    assert not result.ok
    assert any("nesting too deep" in error for error in result.errors)


# ---------------------------------------------------------------------------
# Components
# ---------------------------------------------------------------------------

def test_component_map_validates_against_real_groups() -> None:
    mapping = _mapping()
    result = validate_component_map(CHARACTER_SVG, mapping)
    assert result.ok, result.errors
    assert "costume" in result.component_ids


def test_component_map_digest_and_missing_group_rejected() -> None:
    mapping = _mapping()
    changed = CHARACTER_SVG.replace("#78965B", "#000000")
    result = validate_component_map(changed, mapping)
    assert not result.ok
    assert any("digest" in error for error in result.errors)
    bad = _mapping()
    bad.components.append(_component("ghost", "does-not-exist", "x"))
    result = validate_component_map(CHARACTER_SVG, bad)
    assert not result.ok
    assert any("not found in SVG" in error for error in result.errors)


def test_component_anchor_outside_bbox_rejected() -> None:
    bad = _mapping()
    bad.components[1].bbox = [0, 0, 10, 10]
    result = validate_component_map(CHARACTER_SVG, bad)
    assert not result.ok
    assert any("outside" in error for error in result.errors)


def test_component_parent_cycle_rejected() -> None:
    bad = _mapping()
    bad.components[1].parent = "costume"
    bad.components[2].parent = "torso"
    result = validate_component_map(CHARACTER_SVG, bad)
    assert not result.ok
    assert any("cycle" in error for error in result.errors)


# ---------------------------------------------------------------------------
# Bounded revision
# ---------------------------------------------------------------------------

def test_recolour_is_scoped_to_selected_component() -> None:
    result = apply_vector_revision(CHARACTER_SVG, _mapping(), _revision())
    assert result.ok, result.errors
    assert result.revised_sha256 != result.original_sha256
    assert result.diff
    # Costume changed but head/torso fills remain untouched.
    assert 'fill="#B45450"' in result.svg
    assert 'fill="#E8D2BE"' in result.svg  # face
    assert 'fill="#78965B"' in result.svg  # torso
    revised = validate_svg_text(result.svg)
    assert revised.ok, revised.errors


def test_transform_visibility_and_text_revisions() -> None:
    rotate = apply_vector_revision(
        CHARACTER_SVG, _mapping(),
        _revision(component_id="arm-left", op="transform",
                  params={"transform": "rotate(-8 68 132)"}))
    assert rotate.ok, rotate.errors
    assert 'transform="rotate(-8 68 132)"' in rotate.svg

    hidden = apply_vector_revision(
        CHARACTER_SVG, _mapping(),
        _revision(component_id="emblem", op="visibility",
                  params={"visible": False}))
    assert hidden.ok, hidden.errors
    assert 'display="none"' in hidden.svg

    text = apply_vector_revision(
        CHARACTER_SVG, _mapping(),
        _revision(component_id="label", op="update_text",
                  params={"element_id": "name-label", "text": "BEA"}))
    assert text.ok, text.errors
    assert "BEA" in text.svg


def test_revision_rejects_unknown_component_and_bad_transform() -> None:
    with pytest.raises(VectorError, match="unknown component"):
        apply_vector_revision(
            CHARACTER_SVG, _mapping(),
            _revision(component_id="ghost", op="visibility", params={}))
    bad = apply_vector_revision(
        CHARACTER_SVG, _mapping(),
        _revision(component_id="arm-left", op="transform",
                  params={"transform": "skewX(12)"}))
    assert not bad.ok
    assert any("not allowed" in error for error in bad.errors)


def test_recolour_rejects_invalid_colour() -> None:
    result = apply_vector_revision(
        CHARACTER_SVG, _mapping(),
        _revision(params={"color": "javascript:alert(1)", "attribute": "fill"}))
    assert not result.ok
    assert any("invalid colour" in error for error in result.errors)


# ---------------------------------------------------------------------------
# Rendering / integration
# ---------------------------------------------------------------------------

def _rsvg_available() -> bool:
    try:
        find_rsvg()
        return True
    except VectorRenderError:
        return False


@pytest.mark.skipif(not _rsvg_available(), reason="rsvg-convert not installed")
def test_render_svg_to_png(tmp_path: Path) -> None:
    svg = tmp_path / "character.svg"
    svg.write_text(CHARACTER_SVG, encoding="utf-8")
    png = render_svg(svg, tmp_path / "character.png", size=128)
    assert png.is_file() and png.stat().st_size > 0
    from PIL import Image
    with Image.open(png) as image:
        assert image.size == (128, 128)


def test_render_rejects_unsafe_svg(tmp_path: Path) -> None:
    svg = tmp_path / "bad.svg"
    svg.write_text(CHARACTER_SVG.replace("</svg>", "<script/></svg>"),
                   encoding="utf-8")
    with pytest.raises(VectorRenderError, match="unsafe/invalid"):
        render_svg(svg, tmp_path / "bad.png")


def test_render_timeout_raises(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    svg = tmp_path / "character.svg"
    svg.write_text(CHARACTER_SVG, encoding="utf-8")

    def timeout(*args, **kwargs):
        raise subprocess.TimeoutExpired("rsvg", 1)

    monkeypatch.setattr(subprocess, "run", timeout)
    with pytest.raises(VectorRenderError, match="timed out"):
        render_svg(svg, tmp_path / "out.png", timeout_s=1)


def test_asset_entry_compatibility(tmp_path: Path) -> None:
    svg = tmp_path / "character.svg"
    svg.write_text(CHARACTER_SVG, encoding="utf-8")
    digest = hashlib.sha256(svg.read_bytes()).hexdigest()
    entry = AssetEntry(id="CHAR-VS01", version="v1", kind=AssetKind.CHARACTER,
                       path="character.svg", sha256=digest,
                       tags=["svg", "vector", "vs-01"],
                       provenance={"profile": "vs-01/0.1"})
    assert entry.ref == "CHAR-VS01@v1"
    assert entry.sha256 == digest


def test_revision_publication_integrity(tmp_path: Path) -> None:
    from video_models.execution import publication_complete, publish_outputs

    result = apply_vector_revision(CHARACTER_SVG, _mapping(), _revision())
    assert result.ok, result.errors
    staging = tmp_path / "staging"
    outputs = tmp_path / "outputs"
    staging.mkdir()
    write_svg_text(staging / "character.svg", result.svg)
    published = publish_outputs(staging, outputs, ["character.svg"])
    assert published[0].is_file()
    assert publication_complete(outputs)
    assert hashlib.sha256(published[0].read_bytes()).hexdigest() == result.revised_sha256
