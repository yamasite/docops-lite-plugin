import json
from pathlib import Path

import pytest

from docops_evidence import (
    REQUIRED_SLOTS,
    evaluate_evidence,
    inventory_source_ids,
    load_evidence,
    main,
)


def complete_evidence() -> dict:
    claim_id = "CLM-20260924-001"
    return {
        "schema_version": "docops/evidence-map/v1",
        "document": "docs/quickstart.md",
        "audience": "dual",
        "claims": [
            {
                "claim_id": claim_id,
                "location": "docs/quickstart.md:L10-L40",
                "claim": "The documented local workflow is supported.",
                "critical": True,
                "status": "supported",
                "source_ids": ["SRC-20260924-001"],
            }
        ],
        "requirements": {
            slot: {"status": "supported", "claim_ids": [claim_id]}
            for slot in REQUIRED_SLOTS
        },
        "execution": {
            "status": "not_run",
            "reason": "Execution is outside the current authorization.",
        },
    }


def test_complete_evidence_passes_without_execution_requirement():
    report = evaluate_evidence(complete_evidence(), stage="release")

    assert report["coverage_status"] == "passed"
    assert report["covered_slots"] == len(REQUIRED_SLOTS)
    assert report["blocker_count"] == 0
    assert report["execution_status"] == "not_run"


def test_missing_requirement_blocks_release():
    evidence = complete_evidence()
    del evidence["requirements"]["termination"]

    report = evaluate_evidence(evidence, stage="release")

    assert report["coverage_status"] == "failed"
    assert any(issue["rule_id"] == "EVD001" for issue in report["issues"])
    assert report["blocker_count"] == 1


def test_missing_requirement_is_warning_in_draft():
    evidence = complete_evidence()
    evidence["requirements"]["inputs"] = {
        "status": "missing",
        "next_action": "Ask the owner for the required input schema.",
    }

    report = evaluate_evidence(evidence, stage="draft")

    assert report["blocker_count"] == 0
    assert report["issues"][0]["severity"] == "warn"


def test_missing_evidence_requires_next_action():
    evidence = complete_evidence()
    evidence["requirements"]["recovery"] = {"status": "missing"}

    report = evaluate_evidence(evidence, stage="release")

    issue_types = {issue["type"] for issue in report["issues"]}
    assert "UNSUPPORTED_REQUIREMENT" in issue_types
    assert "NEXT_ACTION_REQUIRED" in issue_types


def test_not_applicable_requires_reason():
    evidence = complete_evidence()
    evidence["requirements"]["idempotency"] = {
        "status": "not_applicable"
    }

    report = evaluate_evidence(evidence, stage="release")

    assert any(
        issue["type"] == "NOT_APPLICABLE_REASON_REQUIRED"
        for issue in report["issues"]
    )


def test_supported_claim_requires_source_id():
    evidence = complete_evidence()
    evidence["claims"][0]["source_ids"] = []

    report = evaluate_evidence(evidence, stage="release")

    assert any(
        issue["type"] == "SOURCE_REQUIRED" for issue in report["issues"]
    )


def test_inventory_rejects_unknown_source_id():
    evidence = complete_evidence()

    report = evaluate_evidence(
        evidence,
        stage="release",
        known_source_ids={"SRC-20260924-999"},
    )

    assert any(
        issue["type"] == "UNKNOWN_SOURCE_ID" for issue in report["issues"]
    )


def test_unsupported_critical_claim_blocks_release():
    evidence = complete_evidence()
    evidence["claims"][0]["status"] = "conflict"
    evidence["claims"][0]["source_ids"] = []

    report = evaluate_evidence(evidence, stage="release")

    assert any(
        issue["type"] == "UNSUPPORTED_CRITICAL_CLAIM"
        for issue in report["issues"]
    )


def test_failed_execution_always_blocks():
    evidence = complete_evidence()
    evidence["execution"] = {
        "status": "failed",
        "command": "tool run",
        "checked_at": "2026-09-24T08:30:00Z",
        "evidence": "exit code 1",
    }

    report = evaluate_evidence(evidence, stage="draft")

    assert any(
        issue["type"] == "EXECUTION_FAILED" for issue in report["issues"]
    )
    assert report["blocker_count"] == 1
    assert report["coverage_status"] == "passed"
    assert report["gate_status"] == "failed"


def test_failed_execution_requires_audit_fields():
    evidence = complete_evidence()
    evidence["execution"] = {"status": "failed"}

    report = evaluate_evidence(evidence, stage="release")

    assert sum(
        issue["type"] == "EXECUTION_EVIDENCE_REQUIRED"
        for issue in report["issues"]
    ) == 3


def test_required_execution_blocks_not_run_at_release():
    report = evaluate_evidence(
        complete_evidence(),
        stage="release",
        require_execution=True,
    )

    assert any(
        issue["type"] == "EXECUTION_REQUIRED" for issue in report["issues"]
    )
    assert report["blocker_count"] == 1


def test_passed_execution_requires_audit_fields():
    evidence = complete_evidence()
    evidence["execution"] = {"status": "passed"}

    report = evaluate_evidence(evidence, stage="release")

    assert sum(
        issue["type"] == "EXECUTION_EVIDENCE_REQUIRED"
        for issue in report["issues"]
    ) == 3
    assert report["coverage_status"] == "passed"


def test_unmapped_critical_claim_blocks_release():
    evidence = complete_evidence()
    evidence["claims"].append(
        {
            "claim_id": "CLM-20260924-002",
            "location": "docs/quickstart.md:L42",
            "claim": "A second critical claim.",
            "critical": True,
            "status": "supported",
            "source_ids": ["SRC-20260924-001"],
        }
    )

    report = evaluate_evidence(evidence, stage="release")

    assert any(
        issue["type"] == "UNMAPPED_CRITICAL_CLAIM"
        for issue in report["issues"]
    )


def test_inventory_source_ids_reads_registry(tmp_path: Path):
    inventory = tmp_path / "inventory.md"
    inventory.write_text(
        "| SRC-20260924-001 | file | docs/a.md:L1 | v1 | claim | now |\n",
        encoding="utf-8",
    )

    assert inventory_source_ids(inventory) == {"SRC-20260924-001"}


def test_load_evidence_rejects_unknown_schema(tmp_path: Path):
    path = tmp_path / "evidence.json"
    path.write_text(
        json.dumps({"schema_version": "unknown"}),
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="unsupported evidence map schema"):
        load_evidence(path)


def test_main_emits_json_and_blocker_exit(
    monkeypatch, tmp_path: Path, capsys
):
    evidence = complete_evidence()
    del evidence["requirements"]["success"]
    path = tmp_path / "evidence.json"
    path.write_text(json.dumps(evidence), encoding="utf-8")
    monkeypatch.setattr(
        "sys.argv",
        [
            "docops_evidence.py",
            "--evidence",
            str(path),
            "--stage",
            "release",
            "--format",
            "json",
        ],
    )

    with pytest.raises(SystemExit) as exc_info:
        main()

    report = json.loads(capsys.readouterr().out)
    assert exc_info.value.code == 2
    assert report["schema_version"] == "docops/evidence-report/v1"
    assert report["coverage_status"] == "failed"
