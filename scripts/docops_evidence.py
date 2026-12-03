#!/usr/bin/env python3
"""Validate claim-level evidence coverage for a DocOps document."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any, Optional


STAGES = ("draft", "review", "release")
AUDIENCES = ("human", "agent", "dual")
REQUIREMENT_STATUSES = (
    "supported",
    "not_applicable",
    "missing",
    "conflict",
)
EXECUTION_STATUSES = ("not_run", "passed", "failed", "blocked")
REQUIRED_SLOTS = (
    "task",
    "prerequisites",
    "inputs",
    "steps",
    "success",
    "recovery",
    "side_effects",
    "idempotency",
    "retry",
    "termination",
)
SOURCE_ID_PATTERN = re.compile(r"^SRC-\d{8}-\d{3}$")
CLAIM_ID_PATTERN = re.compile(r"^CLM-\d{8}-\d{3}$")


def load_evidence(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"cannot load evidence map {path}: {exc}") from exc
    if not isinstance(value, dict):
        raise ValueError("evidence map must contain a JSON object")
    if value.get("schema_version") != "docops/evidence-map/v1":
        raise ValueError("unsupported evidence map schema")
    if value.get("audience") not in AUDIENCES:
        raise ValueError("audience must be human, agent, or dual")
    if not isinstance(value.get("document"), str) or not value["document"]:
        raise ValueError("document must be a non-empty string")
    if not isinstance(value.get("claims"), list):
        raise ValueError("claims must be an array")
    if not isinstance(value.get("requirements"), dict):
        raise ValueError("requirements must be an object")
    if not isinstance(value.get("execution"), dict):
        raise ValueError("execution must be an object")
    return value


def inventory_source_ids(path: Optional[Path]) -> Optional[set[str]]:
    if path is None:
        return None
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise ValueError(f"cannot load inventory {path}: {exc}") from exc
    return set(re.findall(r"\bSRC-\d{8}-\d{3}\b", text))


def stage_severity(stage: str, draft: str = "warn") -> str:
    return draft if stage == "draft" else "blocker"


def add_issue(
    issues: list[dict[str, Any]],
    rule_id: str,
    issue_type: str,
    severity: str,
    location: str,
    message: str,
) -> None:
    issues.append(
        {
            "rule_id": rule_id,
            "type": issue_type,
            "severity": severity,
            "location": location,
            "message": message,
        }
    )


def validate_source_ids(
    source_ids: Any,
    *,
    location: str,
    issues: list[dict[str, Any]],
    known_source_ids: Optional[set[str]],
) -> bool:
    if not isinstance(source_ids, list) or not source_ids:
        add_issue(
            issues,
            "EVD002",
            "SOURCE_REQUIRED",
            "blocker",
            location,
            "Supported evidence must reference at least one source ID.",
        )
        return False

    valid = True
    for source_id in source_ids:
        if not isinstance(source_id, str) or not SOURCE_ID_PATTERN.fullmatch(
            source_id
        ):
            add_issue(
                issues,
                "EVD002",
                "INVALID_SOURCE_ID",
                "blocker",
                location,
                f"Invalid source ID: {source_id!r}.",
            )
            valid = False
        elif (
            known_source_ids is not None
            and source_id not in known_source_ids
        ):
            add_issue(
                issues,
                "EVD005",
                "UNKNOWN_SOURCE_ID",
                "blocker",
                location,
                f"Source ID is absent from the inventory: {source_id}.",
            )
            valid = False
    return valid


def evaluate_evidence(
    evidence: dict[str, Any],
    *,
    stage: str = "review",
    known_source_ids: Optional[set[str]] = None,
    require_execution: bool = False,
) -> dict[str, Any]:
    if stage not in STAGES:
        raise ValueError(f"invalid stage: {stage}")

    issues: list[dict[str, Any]] = []
    claims_by_id: dict[str, dict[str, Any]] = {}

    for index, claim in enumerate(evidence["claims"]):
        location = f"claims[{index}]"
        if not isinstance(claim, dict):
            add_issue(
                issues,
                "EVD006",
                "INVALID_CLAIM",
                "blocker",
                location,
                "Each claim must be an object.",
            )
            continue
        claim_id = claim.get("claim_id")
        if (
            not isinstance(claim_id, str)
            or not CLAIM_ID_PATTERN.fullmatch(claim_id)
            or claim_id in claims_by_id
        ):
            add_issue(
                issues,
                "EVD006",
                "INVALID_CLAIM_ID",
                "blocker",
                location,
                "Claim ID must be unique and use CLM-YYYYMMDD-NNN: "
                f"{claim_id!r}.",
            )
            continue
        claims_by_id[claim_id] = claim
        claim_text = claim.get("claim")
        if not isinstance(claim_text, str) or not claim_text.strip():
            add_issue(
                issues,
                "EVD006",
                "CLAIM_TEXT_REQUIRED",
                stage_severity(stage),
                location,
                "A claim requires a concrete assertion.",
            )
        status = claim.get("status")
        if status not in REQUIREMENT_STATUSES:
            add_issue(
                issues,
                "EVD006",
                "INVALID_CLAIM_STATUS",
                "blocker",
                location,
                f"Invalid claim status: {status!r}.",
            )
            continue
        if not isinstance(claim.get("location"), str) or not claim["location"]:
            add_issue(
                issues,
                "EVD006",
                "CLAIM_LOCATION_REQUIRED",
                stage_severity(stage),
                location,
                "A claim requires an exact document location.",
            )
        if status == "supported":
            validate_source_ids(
                claim.get("source_ids"),
                location=location,
                issues=issues,
                known_source_ids=known_source_ids,
            )
        elif claim.get("critical", True):
            add_issue(
                issues,
                "EVD006",
                "UNSUPPORTED_CRITICAL_CLAIM",
                stage_severity(stage),
                location,
                f"Critical claim {claim_id} is {status}.",
            )

    requirements = evidence["requirements"]
    referenced_claim_ids: set[str] = set()
    for slot in REQUIRED_SLOTS:
        location = f"requirements.{slot}"
        requirement = requirements.get(slot)
        if not isinstance(requirement, dict):
            add_issue(
                issues,
                "EVD001",
                "REQUIREMENT_MISSING",
                stage_severity(stage),
                location,
                f"Required evidence slot is absent: {slot}.",
            )
            continue
        status = requirement.get("status")
        if status not in REQUIREMENT_STATUSES:
            add_issue(
                issues,
                "EVD001",
                "INVALID_REQUIREMENT_STATUS",
                "blocker",
                location,
                f"Invalid requirement status: {status!r}.",
            )
            continue
        if status == "supported":
            claim_ids = requirement.get("claim_ids")
            if not isinstance(claim_ids, list) or not claim_ids:
                add_issue(
                    issues,
                    "EVD002",
                    "CLAIM_REFERENCE_REQUIRED",
                    stage_severity(stage),
                    location,
                    "A supported requirement must reference at least one "
                    "claim.",
                )
                continue
            for claim_id in claim_ids:
                if isinstance(claim_id, str):
                    referenced_claim_ids.add(claim_id)
                claim = claims_by_id.get(claim_id)
                if claim is None:
                    add_issue(
                        issues,
                        "EVD002",
                        "UNKNOWN_CLAIM_ID",
                        "blocker",
                        location,
                        "Requirement references an unknown claim: "
                        f"{claim_id}.",
                    )
                elif claim.get("status") != "supported":
                    add_issue(
                        issues,
                        "EVD003",
                        "UNSUPPORTED_REQUIREMENT",
                        stage_severity(stage),
                        location,
                        f"Requirement references claim {claim_id} with status "
                        f"{claim.get('status')}.",
                    )
        elif status == "not_applicable":
            reason = requirement.get("reason")
            if not isinstance(reason, str) or not reason.strip():
                add_issue(
                    issues,
                    "EVD004",
                    "NOT_APPLICABLE_REASON_REQUIRED",
                    stage_severity(stage),
                    location,
                    "A not_applicable requirement needs a concrete reason.",
                )
        else:
            add_issue(
                issues,
                "EVD003",
                "UNSUPPORTED_REQUIREMENT",
                stage_severity(stage),
                location,
                f"Required evidence slot is {status}: {slot}.",
            )
            if not isinstance(
                requirement.get("next_action"), str
            ) or not requirement["next_action"].strip():
                add_issue(
                    issues,
                    "EVD003",
                    "NEXT_ACTION_REQUIRED",
                    stage_severity(stage),
                    location,
                    "Missing or conflicting evidence requires a next action.",
                )

    for claim_id, claim in claims_by_id.items():
        is_unmapped = claim_id not in referenced_claim_ids
        if claim.get("critical", True) and is_unmapped:
            add_issue(
                issues,
                "EVD006",
                "UNMAPPED_CRITICAL_CLAIM",
                stage_severity(stage),
                f"claims.{claim_id}",
                "A critical claim is not mapped to any required slot.",
            )

    execution = evidence["execution"]
    execution_status = execution.get("status")
    if execution_status not in EXECUTION_STATUSES:
        add_issue(
            issues,
            "EVD007",
            "INVALID_EXECUTION_STATUS",
            "blocker",
            "execution.status",
            f"Invalid execution status: {execution_status!r}.",
        )
    elif execution_status == "failed":
        add_issue(
            issues,
            "EVD007",
            "EXECUTION_FAILED",
            "blocker",
            "execution.status",
            "A recorded execution failed.",
        )
    elif require_execution and execution_status != "passed":
        add_issue(
            issues,
            "EVD008",
            "EXECUTION_REQUIRED",
            stage_severity(stage, "info"),
            "execution.status",
            f"Execution is required but its status is {execution_status}.",
        )

    if execution_status in {"passed", "failed"}:
        for field in ("command", "checked_at", "evidence"):
            if not execution.get(field):
                add_issue(
                    issues,
                    "EVD009",
                    "EXECUTION_EVIDENCE_REQUIRED",
                    "blocker",
                    f"execution.{field}",
                    f"Passed execution requires {field}.",
                )
    elif execution_status in {"not_run", "blocked"}:
        if not isinstance(execution.get("reason"), str) or not execution[
            "reason"
        ].strip():
            add_issue(
                issues,
                "EVD009",
                "EXECUTION_REASON_REQUIRED",
                stage_severity(stage),
                "execution.reason",
                f"Execution status {execution_status} requires a reason.",
            )

    blockers = sum(issue["severity"] == "blocker" for issue in issues)
    warnings = sum(issue["severity"] == "warn" for issue in issues)
    information = sum(issue["severity"] == "info" for issue in issues)
    coverage_blockers = sum(
        issue["severity"] == "blocker"
        and issue["rule_id"] not in {"EVD007", "EVD008", "EVD009"}
        for issue in issues
    )
    covered_slots = sum(
        isinstance(requirements.get(slot), dict)
        and requirements[slot].get("status")
        in {"supported", "not_applicable"}
        for slot in REQUIRED_SLOTS
    )
    return {
        "schema_version": "docops/evidence-report/v1",
        "document": evidence["document"],
        "audience": evidence["audience"],
        "stage": stage,
        "required_slots": len(REQUIRED_SLOTS),
        "covered_slots": covered_slots,
        "coverage_status": (
            "passed"
            if coverage_blockers == 0
            and covered_slots == len(REQUIRED_SLOTS)
            else "failed"
        ),
        "execution_status": execution_status,
        "execution_required": require_execution,
        "gate_status": "passed" if blockers == 0 else "failed",
        "issue_count": len(issues),
        "blocker_count": blockers,
        "warning_count": warnings,
        "info_count": information,
        "issues": issues,
    }


def render_text(report: dict[str, Any]) -> str:
    lines = [
        "# DocOps Lite Evidence Report",
        f"- document: {report['document']}",
        f"- audience: {report['audience']}",
        f"- stage: {report['stage']}",
        (
            f"- coverage: {report['covered_slots']}/"
            f"{report['required_slots']} ({report['coverage_status']})"
        ),
        (
            f"- execution: {report['execution_status']} "
            f"(required: {str(report['execution_required']).lower()})"
        ),
        f"- gate: {report['gate_status']}",
        (
            f"- issues: {report['issue_count']} "
            f"(blockers: {report['blocker_count']}, "
            f"warnings: {report['warning_count']}, "
            f"info: {report['info_count']})"
        ),
        "",
    ]
    if not report["issues"]:
        return "\n".join([*lines, "No evidence issues found."])
    lines.extend(
        [
            "| Severity | Rule ID | Type | Location | Message |",
            "|---|---|---|---|---|",
        ]
    )
    for issue in report["issues"]:
        message = issue["message"].replace("|", "\\|")
        lines.append(
            f"| {issue['severity']} | {issue['rule_id']} | "
            f"{issue['type']} | {issue['location']} | {message} |"
        )
    return "\n".join(lines)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--evidence", required=True, type=Path)
    parser.add_argument("--inventory", type=Path)
    parser.add_argument("--stage", choices=STAGES, default="review")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    parser.add_argument("--require-execution", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    try:
        evidence = load_evidence(args.evidence)
        known_source_ids = inventory_source_ids(args.inventory)
        report = evaluate_evidence(
            evidence,
            stage=args.stage,
            known_source_ids=known_source_ids,
            require_execution=args.require_execution,
        )
    except ValueError as exc:
        print(f"error: {exc}")
        raise SystemExit(1) from exc

    if args.format == "json":
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(render_text(report))
    raise SystemExit(2 if report["blocker_count"] else 0)


if __name__ == "__main__":
    main()
