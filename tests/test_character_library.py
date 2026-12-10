"""VH-04 WP-I tests: production catalogue reuses library.py code.

The catalogue DATA is new (harness character line); the Catalogue model,
lookup, and integrity verification are the proven library implementation.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from video_harness.characters import CharacterStore
from video_runtime.library import AssetKind, Catalogue, load_catalogue


def _repo_root() -> Path:
    return Path(__file__).resolve().parents[1]


def test_production_catalogue_loads_and_verifies() -> None:
    catalogue = load_catalogue(_repo_root() / "characters" / "catalogue.json")
    entry = catalogue.get(AssetKind.CHARACTER, "char-001-portrait")
    assert entry.inline["character_id"] == "CHAR-001"
    assert entry.inline["digest"] == (
        "cb3ddbbeca2ea91c5840bf4016d45d7c87062f4aa0beaadca38a61fda0630833")
    assert catalogue.verify(_repo_root() / "characters" / "catalogue.json") == []


def test_character_record_matches_catalogue_entry() -> None:
    record = CharacterStore(_repo_root() / "characters").load("CHAR-001")
    catalogue = load_catalogue(_repo_root() / "characters" / "catalogue.json")
    entry = catalogue.get(AssetKind.CHARACTER, "char-001-portrait")
    ref = record.appearances[0].references[0]
    assert entry.inline["digest"] == ref.digest
    assert entry.inline["source_run"] == ref.run_id


def test_two_shots_can_share_one_character_asset() -> None:
    catalogue = load_catalogue(_repo_root() / "characters" / "catalogue.json")
    first = catalogue.get(AssetKind.CHARACTER, "char-001-portrait")
    second = catalogue.get(AssetKind.CHARACTER, "char-001-portrait")
    assert first == second  # one canonical entry: no duplicated asset
    assert first.inline["digest"] == (
        "cb3ddbbeca2ea91c5840bf4016d45d7c87062f4aa0beaadca38a61fda0630833")
    assert sum(1 for e in catalogue.entries if e.id == "char-001-portrait") == 1
