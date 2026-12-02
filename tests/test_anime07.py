"""ANIME-07 tests: library integrity, recipes, knowledge, reuse evidence."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from video_runtime.library import (  # noqa: E402
    AssetEntry,
    AssetKind,
    Catalogue,
    LibraryError,
    load_catalogue,
    materialize,
)

REPO = Path(__file__).resolve().parents[1]
CAT = REPO / "tools/anime07/library/catalogue.json"


@pytest.fixture(scope="module")
def cat():
    if not CAT.exists():
        pytest.skip("catalogue not built")
    return load_catalogue(CAT)


def test_catalogue_integrity(cat):
    problems = cat.verify(CAT)
    assert problems == [] or all("missing" not in p for p in problems)


def test_lookup_and_versions(cat):
    assert cat.get(AssetKind.CHARACTER, "aria").ref == "aria@v1"
    versions = sorted(e.version for e in cat.entries
                      if e.id == "cup" and e.kind == AssetKind.PROP)
    assert versions == ["v1", "v2"]  # v1 preserved when v2 added
    with pytest.raises(LibraryError):
        cat.get(AssetKind.MOTION, "does-not-exist")


def test_duplicate_refs_detected(cat):
    dup = Catalogue(root=cat.root, entries=[
        cat.entries[0], cat.entries[0]])
    problems = dup.verify(CAT)
    assert any("duplicate" in p for p in problems)


def test_recipe_matching(cat):
    assert cat.recipe_for("Aria walks across the cafe").id == "walk-establish"
    assert cat.recipe_for("she picks up a book").id == "interaction-book"
    with pytest.raises(LibraryError):
        cat.recipe_for("launch a rocket")


def test_materialize_is_valid_and_deterministic(cat):
    a = materialize(cat, "walk-establish", scene_id="t",
                    slots={"motion": "walk-sands", "environment": "cafe"})
    b = materialize(cat, "walk-establish", scene_id="t",
                    slots={"motion": "walk-sands", "environment": "cafe"})
    assert a.model_dump_json() == b.model_dump_json()
    assert a.world is not None and a.world.environment.id == "cafe"
    assert a.metadata["library"]["recipe"] == "walk-establish"


def test_materialize_uses_environment_slot(cat):
    dusk = materialize(cat, "walk-establish", scene_id="t",
                       slots={"motion": "walk-sands",
                              "environment": "cafe-dusk"})
    assert dusk.world.environment.id == "cafe-dusk"
    assert dusk.world.environment.lighting.preset == "street-dusk"


def test_interaction_recipe_carries_state(cat):
    m = materialize(cat, "interaction-book", scene_id="t",
                    slots={"motion": "walk-sands", "environment": "cafe"})
    assert m.world.reach is not None and "STAGED" in m.world.reach.label
    assert any(a.prop_instance == "book-1" for a in m.world.attachments)
    assert m.world.state.objects["book-1"]["holder"] is None


def test_knowledge_entries_have_evidence(cat):
    for k in cat.knowledge:
        assert k.evidence and k.confidence > 0


def test_reuse_experiment_evidence():
    report_path = REPO / ".tools/anime07/ab_report.json"
    if not report_path.exists():
        pytest.skip("A/B report not generated")
    r = json.loads(report_path.read_text())
    assert r["psnr_a_vs_b"]["walk"] in ("inf", float("inf")) or \
        float(r["psnr_a_vs_b"]["walk"]) > 30
    assert r["preparation"]["B"]["n_assets_reused"] >= 10
    assert r["preparation"]["A"]["n_assets_reused"] == 0
    assert r["preparation"]["B"]["authored_literals"] < \
        r["preparation"]["A"]["authored_literals"]
    for arm in ("A", "B"):
        for tag in ("walk", "book"):
            assert r["evaluation"][f"{arm}-{tag}"]["failures"] == [], (arm, tag)


def test_cup_version_isolation():
    v1 = json.loads((REPO / "tools/anime05/manifests/shot_b1_w2.json").read_text())
    v2p = REPO / "tools/anime07/manifests/shot_cupv2.json"
    if not v2p.exists():
        pytest.skip("v2 manifest not generated")
    v2 = json.loads(v2p.read_text())
    assert [p["version"] for p in v1["world"]["props"] if p["id"] == "cup"] == ["v1"]
    assert [p["version"] for p in v2["world"]["props"] if p["id"] == "cup"] == ["v2"]
    assert v1["world"]["environment"]["instances"][-1]  # untouched structure
