"""Phase 04 programme documents and capability-inventory contract tests."""

from __future__ import annotations

import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
DOCS = REPO / "docs" / "research" / "vector-synthesis"
INVENTORY = DOCS / "VIDEO-PHASE-04-CAPABILITY-INVENTORY.json"

PROGRAMME_DOCS = [
    "VIDEO-PHASE-04-PLAN.md",
    "VIDEO-PHASE-04-BASELINE.md",
    "VIDEO-PHASE-04-INTEGRATION-LEDGER.md",
    "VIDEO-PHASE-04-QUALITY-BENCHMARK.md",
    "VIDEO-PHASE-04-RESOURCE-POLICY.md",
    "VP-03-PRODUCTION-PROPOSAL.md",
]


def _json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def test_programme_documents_exist_and_are_substantive() -> None:
    for name in PROGRAMME_DOCS:
        path = DOCS / name
        assert path.exists(), name
        assert len(path.read_text(encoding="utf-8")) > 1000, name


def test_capability_inventory_contract() -> None:
    inventory = _json(INVENTORY)
    assert inventory["baseline"]["commit"] == "1e66adf"
    assert inventory["baseline"]["programme_merge_commit"] == "d08fcba"
    assert inventory["baseline"]["canonical_tests"] == 516
    assert inventory["baseline"]["programme_contract_tests"] == 8
    assert inventory["baseline"]["combined_tests_after_programme_merge"] == 524
    capabilities = inventory["capabilities"]
    assert len(capabilities) == 41
    ids = [item["id"] for item in capabilities]
    assert len(ids) == len(set(ids))
    vocabulary = set(inventory["status_vocabulary"])
    for item in capabilities:
        assert item["status"] in vocabulary
        assert item["artistic_qualification"] != "PASS"
        if item["status"] == "unsupported":
            assert item["executable"] is False
            assert item["production_ready"] is False


def test_no_capability_is_claimed_artistically_qualified() -> None:
    inventory = _json(INVENTORY)
    assert "artistically_qualified" in inventory["status_vocabulary"]
    assert not any(item["status"] == "artistically_qualified"
                   for item in inventory["capabilities"])
    assert "NOT_EVALUATED" in inventory["artistic_qualification_note"]


def test_speech_and_actor_contract_boundary_recorded() -> None:
    ledger = (DOCS / "VIDEO-PHASE-04-INTEGRATION-LEDGER.md").read_text(
        encoding="utf-8")
    assert "VM-02 and VA-01 must agree" in ledger
    assert "speech-to-face" in ledger
    assert "VART-01" in ledger
    assert "VE-01" in ledger


def test_vi01b_remains_blocked() -> None:
    ledger = (DOCS / "VIDEO-PHASE-04-INTEGRATION-LEDGER.md").read_text(
        encoding="utf-8")
    assert "VI-01B" in ledger and "BLOCKED" in ledger
    assert "custodian" in ledger
    assert "access isolation" in ledger


def test_vp03_is_not_started_or_frozen() -> None:
    proposal = (DOCS / "VP-03-PRODUCTION-PROPOSAL.md").read_text(
        encoding="utf-8")
    assert "NOT STARTED" in proposal
    assert "No source passage is frozen" in proposal
    assert "30-second" in proposal and "pilot" in proposal


def test_quality_benchmark_does_not_use_a_global_score() -> None:
    benchmark = (DOCS / "VIDEO-PHASE-04-QUALITY-BENCHMARK.md").read_text(
        encoding="utf-8")
    assert "No global quality score" in benchmark
    assert "NOT_EVALUATED" in benchmark
    assert "Owner and independent assessments are stored separately" in benchmark


def test_resource_policy_keeps_prohibitions() -> None:
    policy = (DOCS / "VIDEO-PHASE-04-RESOURCE-POLICY.md").read_text(
        encoding="utf-8")
    for term in ("New checkpoint", "Paid inference", "Ollama",
                 "Jeveration", "12 GB"):
        assert term in policy
