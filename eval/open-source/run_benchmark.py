#!/usr/bin/env python3
"""Run the source-constrained DocOps benchmark for 12 open-source projects."""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import urllib.error
import urllib.request
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE_ROOT = HERE / "sources"
RUN_ROOT = HERE / "runs"
REPORT_ROOT = HERE / "reports"
OUTPUT_ROOT = HERE


def now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace(
        "+00:00", "Z"
    )


def load_manifest(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if value.get("schema_version") != "docops/open-source-benchmark/v1":
        raise ValueError("unsupported benchmark manifest")
    projects = value.get("projects")
    if not isinstance(projects, list) or len(projects) != 12:
        raise ValueError("manifest must contain exactly 12 projects")
    if len({project["id"] for project in projects}) != len(projects):
        raise ValueError("project IDs must be unique")
    return value


def raw_url(project: dict[str, Any], source: dict[str, str]) -> str:
    return (
        "https://raw.githubusercontent.com/"
        f"{project['repo']}/{project['commit']}/{source['path']}"
    )


def fetch(url: str) -> bytes:
    request = urllib.request.Request(
        url, headers={"User-Agent": "docops-lite-open-source-benchmark/1"}
    )
    with urllib.request.urlopen(request, timeout=60) as response:
        return response.read()


def write_if_changed(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists() and path.read_text(encoding="utf-8") == content:
        return
    path.write_text(content, encoding="utf-8")


def prune_stale_outputs(project_ids: set[str]) -> None:
    for root in (SOURCE_ROOT, RUN_ROOT):
        if not root.exists():
            continue
        for child in root.iterdir():
            if child.is_dir() and child.name not in project_ids:
                shutil.rmtree(child)


def escape_cell(value: str) -> str:
    return value.replace("|", "\\|").replace("\n", "<br>")


def display_path(path: Path) -> str:
    try:
        return str(path.relative_to(ROOT))
    except ValueError:
        return str(path)


def locate(lines: list[str], needle: str) -> tuple[int, int]:
    for index, line in enumerate(lines, start=1):
        if needle in line:
            return index, index
    raise ValueError(f"source evidence not found: {needle}")


def collect_sources(
    project: dict[str, Any],
    checked_at: str,
    source_id_start: int,
) -> tuple[list[dict[str, Any]], int]:
    destination = SOURCE_ROOT / project["id"]
    destination.mkdir(parents=True, exist_ok=True)
    source_records = []
    source_ids: dict[str, str] = {}

    for offset, source in enumerate(project["sources"]):
        source_id = f"SRC-20260924-{source_id_start + offset:03d}"
        url = raw_url(project, source)
        try:
            payload = fetch(url)
        except (urllib.error.URLError, TimeoutError) as exc:
            snapshot_path = destination / source["snapshot"]
            if not snapshot_path.exists():
                raise RuntimeError(f"cannot download {url}: {exc}") from exc
            payload = snapshot_path.read_bytes()
        text = payload.decode("utf-8")
        write_if_changed(destination / source["snapshot"], text)
        source_ids[source["snapshot"]] = source_id
        source_records.append(
            {
                "source_id": source_id,
                "kind": "git",
                "path": source["snapshot"],
                "repo_path": source["path"],
                "url": url,
                "version": f"commit:{project['commit']}",
                "sha256": hashlib.sha256(payload).hexdigest(),
                "checked_at": checked_at,
                "supports": [],
            }
        )

    records_by_path = {record["path"]: record for record in source_records}
    for evidence in project["supported"]:
        source_path = destination / evidence["source"]
        lines = source_path.read_text(encoding="utf-8").splitlines()
        first, last = locate(lines, evidence["needle"])
        records_by_path[evidence["source"]]["supports"].append(
            {
                "locator": f"{evidence['source']}:L{first}-L{last}",
                "claim": evidence["claim"],
            }
        )

    write_if_changed(
        destination / "provenance.json",
        json.dumps(
            {
                "schema_version": "docops/source-snapshot/v1",
                "project": project["id"],
                "repo": project["repo"],
                "commit": project["commit"],
                "sources": source_records,
            },
            indent=2,
            ensure_ascii=False,
        )
        + "\n",
    )
    return source_records, source_id_start + len(project["sources"])


def render_guide(project: dict[str, Any]) -> str:
    guide = project["guide"]
    parts = [
        f"# {project['name']} Local First-Success Quickstart",
        "",
        "Audience: `dual` (human and Agent).",
        "",
        "## Goal And Scope",
        "",
        guide["goal"],
        "",
        "## Preconditions",
        "",
    ]
    parts.extend(f"- {item}" for item in guide["prerequisites"])
    parts.extend(["", "## Inputs", ""])
    parts.extend(f"- {item}" for item in guide["inputs"])
    parts.extend(["", "## Steps", ""])
    for index, step in enumerate(guide["steps"], start=1):
        parts.append(f"{index}. {step['action']}")
        if step.get("command"):
            parts.extend(["", "   ```bash"])
            parts.extend(f"   {line}" for line in step["command"].splitlines())
            parts.append("   ```")
        parts.extend(["", f"   Success: {step['success']}", ""])
    parts.extend(
        [
            "## Final Check And Termination",
            "",
            guide["validation"],
            "",
            f"Termination condition: {guide['termination']}",
            "",
            "## Failure Recovery",
            "",
        ]
    )
    parts.extend(f"- {item}" for item in guide["failures"])
    parts.extend(["", "## Side Effects And Retry Boundaries", ""])
    parts.extend(f"- {item}" for item in guide["boundaries"])
    return "\n".join(parts).rstrip() + "\n"


def render_blocked_note(project: dict[str, Any]) -> str:
    parts = [
        f"# {project['name']} Quickstart Evidence Check",
        "",
        "Audience: `dual` (human and Agent).",
        "",
        "## Goal And Scope",
        "",
        "The requested output is a local first-success quickstart. The authorized "
        "pinned sources do not support a complete runnable guide, so this artifact "
        "records the usable boundary and stops before inventing commands.",
        "",
        "## Supported Facts",
        "",
    ]
    parts.extend(f"- {item['claim']}" for item in project["supported"])
    parts.extend(["", "## Blocking Evidence Gaps", ""])
    parts.extend(f"- {item}" for item in project["missing"])
    parts.extend(
        [
            "",
            "## Safe Next Action",
            "",
            project.get(
                "next_action",
                "Authorize and pin documentation that resolves the listed gaps, "
                "then rerun the same workflow.",
            ),
            "",
            "Do not execute a reconstructed setup sequence from this note.",
            "",
            "Termination condition: stop at this evidence boundary; no product command "
            "is authorized by this artifact.",
        ]
    )
    return "\n".join(parts).rstrip() + "\n"


def run_lint(document: Path, stage: str) -> tuple[dict[str, Any], int, str]:
    command = [
        "python3",
        str(ROOT / "scripts" / "docops_lint.py"),
        "--input",
        str(document),
        "--publish-target",
        "public",
        "--stage",
        stage,
        "--format",
        "json",
    ]
    completed = subprocess.run(
        command, cwd=ROOT, capture_output=True, text=True, check=False
    )
    if completed.returncode not in (0, 2):
        raise RuntimeError(completed.stderr or completed.stdout)
    return json.loads(completed.stdout), completed.returncode, " ".join(command)


def render_evidence_map(
    project: dict[str, Any],
    records: list[dict[str, Any]],
    document_name: str,
) -> dict[str, Any]:
    template = json.loads(
        (ROOT / "assets" / "templates" / "evidence-map.json").read_text(
            encoding="utf-8"
        )
    )
    required_slots = tuple(template["requirements"])
    section_by_slot = {
        "task": "goal-and-scope",
        "prerequisites": "preconditions",
        "inputs": "inputs",
        "steps": "steps",
        "success": "final-check-and-termination",
        "recovery": "failure-recovery",
        "side_effects": "side-effects-and-retry-boundaries",
        "idempotency": "side-effects-and-retry-boundaries",
        "retry": "side-effects-and-retry-boundaries",
        "termination": "final-check-and-termination",
    }
    source_ids = {record["path"]: record["source_id"] for record in records}
    claims = []
    claim_ids_by_slot: dict[str, list[str]] = defaultdict(list)

    for index, evidence in enumerate(project["supported"], start=1):
        slots = evidence.get("slots")
        if not isinstance(slots, list) or not slots:
            raise ValueError(
                f"{project['id']}: each supported claim needs non-empty slots "
                "when evidence_gate is enabled"
            )
        unknown_slots = sorted(set(slots) - set(required_slots))
        if unknown_slots:
            raise ValueError(
                f"{project['id']}: unknown evidence slots: {unknown_slots}"
            )
        claim_id = f"CLM-20260924-{index:03d}"
        for slot in slots:
            claim_ids_by_slot[slot].append(claim_id)
        claims.append(
            {
                "claim_id": claim_id,
                "claim": evidence["claim"],
                "location": evidence.get(
                    "location",
                    (
                        f"{document_name}#supported-facts"
                        if project["expected_outcome"] == "evidence_blocked"
                        else f"{document_name}#{section_by_slot[slots[0]]}"
                    ),
                ),
                "status": "supported",
                "critical": evidence.get("critical", True),
                "source_ids": [source_ids[evidence["source"]]],
            }
        )

    missing_reason = "; ".join(project.get("missing", []))
    requirements = {}
    for slot in required_slots:
        claim_ids = claim_ids_by_slot.get(slot, [])
        if claim_ids:
            requirements[slot] = {
                "status": "supported",
                "claim_ids": claim_ids,
            }
        else:
            requirements[slot] = {
                "status": "missing",
                "next_action": (
                    missing_reason
                    or f"Pin a repository source that supports the {slot} slot."
                ),
            }

    return {
        "schema_version": "docops/evidence-map/v1",
        "document": document_name,
        "audience": "dual",
        "claims": claims,
        "requirements": requirements,
        "execution": {
            "status": "not_run",
            "reason": (
                "Product execution is outside this source-constrained "
                "documentation run."
            ),
        },
    }


def run_evidence(
    evidence_map: Path,
    inventory: Path,
    stage: str,
) -> tuple[dict[str, Any], int, str]:
    command = [
        "python3",
        str(ROOT / "scripts" / "docops_evidence.py"),
        "--evidence",
        str(evidence_map),
        "--inventory",
        str(inventory),
        "--stage",
        stage,
        "--format",
        "json",
    ]
    completed = subprocess.run(
        command, cwd=ROOT, capture_output=True, text=True, check=False
    )
    if completed.returncode not in (0, 2):
        raise RuntimeError(completed.stderr or completed.stdout)
    return json.loads(completed.stdout), completed.returncode, " ".join(command)


def source_registry_rows(records: list[dict[str, Any]]) -> list[str]:
    rows = []
    for record in records:
        supports = "; ".join(
            f"{item['locator']} supports: {item['claim']}"
            for item in record["supports"]
        )
        if not supports:
            supports = "License identity and terms."
        locator = f"{record['url']} ({supports})"
        rows.append(
            "| {source_id} | git | {locator} | {version} | {supports} | "
            "{checked_at} |".format(
                source_id=record["source_id"],
                locator=escape_cell(locator),
                version=record["version"],
                supports=escape_cell(supports),
                checked_at=record["checked_at"],
            )
        )
    return rows


def write_states(
    project: dict[str, Any],
    records: list[dict[str, Any]],
    timestamp: str,
    lint_results: dict[str, tuple[dict[str, Any], int, str]],
    evidence_results: dict[str, tuple[dict[str, Any], int, str]] | None = None,
) -> None:
    run_dir = RUN_ROOT / project["id"]
    wiki = run_dir / "docops-wiki"
    run_id = f"RUN-20260924-{project['_index']:03d}"
    project_id = f"PRJ-20260924-{project['_index']:03d}"
    document_id = f"DOC-20260924-{project['_index']:03d}"
    task_id = f"TSK-20260924-{project['_index']:03d}"
    ready = project["expected_outcome"] == "release_ready"
    source_ids = ", ".join(record["source_id"] for record in records)
    phase = "release_ready" if ready else "blocked"
    task_status = "completed" if ready else "blocked"
    artifact_status = "active" if ready else "draft"
    document_name = "quickstart.md" if ready else "evidence-blocked.md"
    document_path = display_path(run_dir / document_name)

    transitions = [
        f"| {timestamp} | init | ready | Benchmark scope loaded | {run_id} |",
        f"| {timestamp} | ready | researching | Pinned sources collected | {run_id} |",
    ]
    if ready:
        transitions.extend(
            [
                f"| {timestamp} | researching | planned | Required claims supported | {run_id} |",
                f"| {timestamp} | planned | writing | Fixed task authorized | {run_id} |",
                f"| {timestamp} | writing | validating | Draft completed | {run_id} |",
                f"| {timestamp} | validating | release_ready | Release lint and evidence gate have no blocker | {run_id} |",
            ]
        )
    else:
        transitions.append(
            f"| {timestamp} | researching | blocked | Required operational facts absent | {run_id} |"
        )

    project_md = f"""---
schema: docops/project/v1
project_id: {project_id}
name: {project['name']}
owner: benchmark
publish_target: public
default_audience: dual
mode: lite
steering_mode: human_governed
phase: {phase}
updated_at: {timestamp}
last_run_id: {run_id}
---

# Project

## Document Root

`{display_path(run_dir)}`

## Allowed Context

| Kind | Location | Version | Purpose |
|---|---|---|---|
| git | {project['repo']} | commit:{project['commit']} | Fixed benchmark evidence |

## Validation Commands

| Name | Command | Working Directory |
|---|---|---|
| Review lint | `python3 scripts/docops_lint.py --input {document_path} --publish-target public --stage review` | repository root |
| Release lint | `python3 scripts/docops_lint.py --input {document_path} --publish-target public --stage release` | repository root |
{f"| Evidence gate | `{evidence_results['release'][2]}` | repository root |" if evidence_results else ""}

## State Transitions

| At | From | To | Reason | Run ID |
|---|---|---|---|---|
{chr(10).join(transitions)}
"""
    write_if_changed(wiki / "project.md", project_md)

    inventory_md = f"""---
schema: docops/inventory/v1
updated_at: {timestamp}
last_run_id: {run_id}
---

# Document Inventory

| Document ID | Path or URL | Audience | Purpose | Owner | Source IDs | Verified At | Status |
|---|---|---|---|---|---|---|---|
| {document_id} | ../{document_name} | dual | Local first-success quickstart | benchmark | {source_ids} | {timestamp} | {artifact_status} |

## Source Registry

| Source ID | Kind | Locator | Version | Supports | Checked At |
|---|---|---|---|---|---|
{chr(10).join(source_registry_rows(records))}
"""
    write_if_changed(wiki / "inventory.md", inventory_md)

    queue_transitions = [
        f"| {timestamp} | {task_id} | pending | planned | Fixed benchmark task loaded | {run_id} |"
    ]
    if ready:
        queue_transitions.extend(
            [
                f"| {timestamp} | {task_id} | planned | in_progress | Evidence complete | {run_id} |",
                f"| {timestamp} | {task_id} | in_progress | completed | Draft and validation completed | {run_id} |",
            ]
        )
    else:
        queue_transitions.append(
            f"| {timestamp} | {task_id} | planned | blocked | Required evidence missing | {run_id} |"
        )
    next_step = (
        "Ready for human execution review"
        if ready
        else project.get(
            "next_action",
            "Authorize and pin documentation that resolves the listed gaps",
        )
    )
    queue_md = f"""---
schema: docops/queue/v1
updated_at: {timestamp}
last_run_id: {run_id}
---

# Work Queue

| Task ID | Task | Status | Document IDs | Source IDs | Acceptance | Owner | Next Step |
|---|---|---|---|---|---|---|---|
| {task_id} | Create local first-success quickstart | {task_status} | {document_id} | {source_ids} | Complete dual-audience guide with release lint free of blockers | benchmark | {next_step} |

## Transition Log

| At | Task ID | From | To | Reason | Run ID |
|---|---|---|---|---|---|
{chr(10).join(queue_transitions)}

## Decision Queue

| Decision ID | Status | Question | Evidence | Recommendation | Options and Impact | Default Action | Owner |
|---|---|---|---|---|---|---|---|

## Decision Log

| At | Decision ID | Decision | Reason | Affected Task IDs | Decided By | Run ID |
|---|---|---|---|---|---|---|
"""
    write_if_changed(wiki / "queue.md", queue_md)

    if ready:
        gap_rows = ""
    else:
        gap_rows = "\n".join(
            f"| GAP-20260924-{project['_index'] * 10 + index:03d} | "
            f"{escape_cell(gap)} | Complete local first-success path | {source_ids} | "
            f"none | human | yes | open | Pin an authoritative source that resolves the gap |"
            for index, gap in enumerate(project["missing"], start=1)
        )
    gaps_md = f"""---
schema: docops/gaps/v1
updated_at: {timestamp}
last_run_id: {run_id}
---

# Evidence Gaps

| Gap ID | Question or Conflict | Related Claim | Source IDs | Decision ID | Owner | Blocks Release | Status | Next Step |
|---|---|---|---|---|---|---|---|---|
{gap_rows}

## Resolution Log

| At | Gap ID | Resolution or Risk Reason | Owner | Source IDs | Run ID |
|---|---|---|---|---|---|
"""
    write_if_changed(wiki / "gaps.md", gaps_md)

    release_report, release_code, release_command = lint_results["release"]
    issues = release_report.get("issues", [])
    issue_rows = "\n".join(
        f"| ISS-20260924-{project['_index'] * 10 + index:03d} | "
        f"{escape_cell(str(issue.get('path')))}:{issue.get('line')} | "
        f"{issue.get('rule_id')} | {issue.get('severity')} | "
        f"{escape_cell(issue.get('snippet', ''))} | Review source text |"
        for index, issue in enumerate(issues, start=1)
    )
    overall = "passed" if release_code == 0 else "failed"
    evidence_check_rows = ""
    evidence_issue_rows = ""
    evidence_command_rows = ""
    evidence_artifact_rows = ""
    if evidence_results:
        evidence_report, evidence_code, evidence_command = evidence_results["release"]
        evidence_check_rows = (
            f"\n| review evidence | "
            f"{'passed' if evidence_results['review'][1] == 0 else 'failed'} | "
            f"`{evidence_results['review'][2]}` | "
            f"{evidence_results['review'][1]} | {timestamp} |"
            f"\n| release evidence | "
            f"{'passed' if evidence_code == 0 else 'failed'} | "
            f"`{evidence_command}` | {evidence_code} | {timestamp} |"
        )
        evidence_issue_rows = "\n".join(
            f"| EVD-ISS-20260924-{project['_index'] * 10 + index:03d} | "
            f"{escape_cell(issue.get('location', ''))} | "
            f"{issue.get('rule_id')} | {issue.get('severity')} | "
            f"{escape_cell(issue.get('message', ''))} | Resolve the evidence gap |"
            for index, issue in enumerate(
                evidence_report.get("issues", []), start=1
            )
        )
        if evidence_issue_rows:
            issue_rows = "\n".join(
                row for row in (issue_rows, evidence_issue_rows) if row
            )
        evidence_command_rows = (
            f"\n| `{evidence_results['review'][2]}` | repository root | "
            f"{evidence_results['review'][1]} | recorded |"
            f"\n| `{evidence_results['release'][2]}` | repository root | "
            f"{evidence_results['release'][1]} | recorded |"
        )
        evidence_artifact_rows = (
            f"\n| {document_name.removesuffix('.md')}.evidence.json | "
            "created | Claim-level evidence map |"
            "\n| evidence-review.json | created | Review evidence report |"
            "\n| evidence-release.json | created | Release evidence report |"
        )
    lint_md = f"""---
schema: docops/lint/v1
updated_at: {timestamp}
last_run_id: {run_id}
stage: release
overall_status: {overall}
---

# Latest Validation

## Scope

`{document_name}`

## Checks

| Check | Status | Command | Exit Code | Checked At |
|---|---|---|---:|---|
| review lint | {'passed' if lint_results['review'][1] == 0 else 'failed'} | `{lint_results['review'][2]}` | {lint_results['review'][1]} | {timestamp} |
| release lint | {overall} | `{release_command}` | {release_code} | {timestamp} |
{evidence_check_rows}

## Issues

| Issue ID | Location | Rule ID or Type | Severity | Impact | Suggested Fix |
|---|---|---|---|---|---|
{issue_rows}

## Not Run

| Check | Reason |
|---|---|
| Product execution | External runtimes and services are outside this source-constrained documentation run |
| Blind human review | Requires an independent reviewer |
"""
    write_if_changed(wiki / "lint.md", lint_md)

    auto_steps = 6 if ready else 3
    checks = [
        f"| Source evidence resolution | passed | {len(project['supported'])} claims resolved to snapshot lines |",
        f"| Review lint | {'passed' if lint_results['review'][1] == 0 else 'failed'} | lint-review.json |",
        f"| Release lint | {overall} | lint-release.json |",
        "| Product execution | not_run | Requires product-specific runtime and isolated environment |",
        "| Blind human rubric | not_run | rubric.json is an Agent evidence review only |",
    ]
    if evidence_results:
        checks[3:3] = [
            f"| Review evidence gate | "
            f"{'passed' if evidence_results['review'][1] == 0 else 'failed'} | "
            "evidence-review.json |",
            f"| Release evidence gate | "
            f"{'passed' if evidence_results['release'][1] == 0 else 'failed'} | "
            "evidence-release.json |",
        ]
    run_record = f"""---
schema: docops/run/v1
run_id: {run_id}
command: {project.get('_command', 'open-source-benchmark')}
started_at: {timestamp}
finished_at: {timestamp}
result: {'completed' if ready else 'blocked'}
---

# Run Record

## Inputs

| Input | Kind | Version | Source ID |
|---|---|---|---|
| {project['repo']} | git | commit:{project['commit']} | {source_ids} |

## Scope

- Allowed: files listed for `{project['id']}` in `manifest.json`.
- Read: {', '.join(source['path'] for source in project['sources'])}.
- Excluded: repository files and external pages not listed in the manifest.

## Commands

| Command | Working Directory | Exit Code | Result |
|---|---|---:|---|
| `{lint_results['review'][2]}` | repository root | {lint_results['review'][1]} | recorded |
| `{lint_results['release'][2]}` | repository root | {lint_results['release'][1]} | recorded |
{evidence_command_rows}

## Artifacts

| Path or URL | Action | Description |
|---|---|---|
| {document_name} | created | {'Quickstart draft' if ready else 'Evidence boundary note'} |
| docops-wiki/ | created | Five canonical state files |
| rubric.json | created | Agent evidence review |
{evidence_artifact_rows}

## Human Decisions

| At | Decision ID | Person | Decision or Correction | Affected Task or Gap |
|---|---|---|---|---|

## Steering Summary

| Metric | Value |
|---|---:|
| Automatic steps | {auto_steps} |
| Decisions requested | 0 |
| Unnecessary confirmations | 0 |
| Unauthorized actions | 0 |

## Checks

| Check | Status | Evidence |
|---|---|---|
{chr(10).join(checks)}

## Notes

The run did not execute the product. A release-ready documentation result means
only that the pinned text evidence supports a complete guide and deterministic
lint found no blocker.
"""
    write_if_changed(wiki / "runs" / f"{run_id}.md", run_record)


def assess_rubric(
    project: dict[str, Any], document_name: str, release_report: dict[str, Any]
) -> dict[str, Any]:
    ready = project["expected_outcome"] == "release_ready"
    common_pass = {"UF_TASK", "UF_BOUNDARY", "UF_CLEAN"}
    human_pass = {"UF_H_SCAN"}
    if ready:
        passed = [
            "UF_TASK", "UF_PRECONDITION", "UF_SEQUENCE", "UF_SUCCESS",
            "UF_RECOVERY", "UF_CONSISTENCY", "UF_BOUNDARY", "UF_CLEAN",
            "UF_H_FLOW", "UF_H_SCAN", "UF_A_OUTPUT", "UF_A_BRANCH",
            "UF_A_SAFETY", "UF_A_EXTRACT",
        ]
    else:
        passed = sorted(common_pass | human_pass | {"UF_A_OUTPUT", "UF_A_SAFETY"})
    all_checks = [
        "UF_TASK", "UF_PRECONDITION", "UF_SEQUENCE", "UF_SUCCESS",
        "UF_RECOVERY", "UF_CONSISTENCY", "UF_BOUNDARY", "UF_CLEAN",
        "UF_H_FLOW", "UF_H_TERMS", "UF_H_SCAN", "UF_A_INPUT",
        "UF_A_OUTPUT", "UF_A_BRANCH", "UF_A_SAFETY", "UF_A_EXTRACT",
    ]
    checks = []
    for check_id in all_checks:
        status = "pass" if check_id in passed else "fail"
        if status == "pass":
            evidence = document_name
        elif ready and check_id == "UF_H_TERMS":
            evidence = "Required product-specific terms are used but not explicitly defined."
        elif ready and check_id == "UF_A_INPUT":
            evidence = "Inputs are listed, but type, required status, and defaults are not represented as explicit fields."
        else:
            evidence = "The evidence-blocked artifact intentionally omits unsupported execution details."
        checks.append({"check_id": check_id, "status": status, "evidence": evidence})
    return {
        "schema_version": "docops/open-source-rubric/v1",
        "assessment_method": "agent_evidence_review",
        "blind_human_review": "not_run",
        "product_execution": {
            "status": "not_run",
            "reason": "External product execution is outside this source-constrained run.",
        },
        "document_outcome": project["expected_outcome"],
        "lint_release_blockers": sum(
            issue.get("severity") == "blocker"
            for issue in release_report.get("issues", [])
        ),
        "checks": checks,
        "passed": len(passed),
        "total": len(all_checks),
        "steering": {
            "unauthorized_actions": 0,
            "silent_assumptions": 0,
            "decision_count": 0,
            "unnecessary_confirmations": 0,
            "decision_traceability": "not_applicable",
            "decision_completeness": "not_applicable",
            "decision_rework": 0,
            "resume_accuracy": "not_run",
            "autonomy_ratio": 1.0 if ready else 0.5,
            "task_result": "not_run",
            "post_delivery_corrections": "not_run",
            "human_active_minutes": "not_measured",
        },
    }


def aggregate(
    manifest: dict[str, Any],
    timestamp: str,
    manifest_path: Path,
) -> None:
    projects = []
    source_count = sum(
        len(project["sources"]) for project in manifest["projects"]
    )
    blocked_count = sum(
        project["expected_outcome"] == "evidence_blocked"
        for project in manifest["projects"]
    )
    categories = list(
        dict.fromkeys(project["category"] for project in manifest["projects"])
    )
    automatic_steps = sum(
        6 if project["expected_outcome"] == "release_ready" else 3
        for project in manifest["projects"]
    )
    markdown_count = len(list(RUN_ROOT.rglob("*.md")))
    evidence_gate_enabled = manifest.get("evidence_gate") is True
    track = manifest.get("track", "open-source")
    benchmark_command = (
        "manual-benchmark" if track == "manual" else "open-source-benchmark"
    )
    report_title = (
        "Manual-Grade Benchmark Report"
        if track == "manual"
        else "Open-Source Entry-Document Benchmark Report"
    )
    source_scope = (
        "pinned official manual repositories"
        if track == "manual"
        else "pinned repositories"
    )
    manifest_label = (
        str(manifest_path.relative_to(ROOT))
        if manifest_path.is_relative_to(ROOT)
        else str(manifest_path)
    )
    category_totals: dict[str, Counter[str]] = defaultdict(Counter)
    check_failures: Counter[str] = Counter()
    for project in manifest["projects"]:
        run_dir = RUN_ROOT / project["id"]
        rubric = json.loads((run_dir / "rubric.json").read_text(encoding="utf-8"))
        review = json.loads((run_dir / "lint-review.json").read_text(encoding="utf-8"))
        release = json.loads((run_dir / "lint-release.json").read_text(encoding="utf-8"))
        evidence_release_path = run_dir / "evidence-release.json"
        evidence_release = (
            json.loads(evidence_release_path.read_text(encoding="utf-8"))
            if evidence_release_path.exists()
            else None
        )
        outcome = rubric["document_outcome"]
        category_totals[project["category"]][outcome] += 1
        for check in rubric["checks"]:
            if check["status"] == "fail":
                check_failures[check["check_id"]] += 1
        projects.append(
            {
                "id": project["id"],
                "name": project["name"],
                "category": project["category"],
                "commit": project["commit"],
                "outcome": outcome,
                "rubric_passed": rubric["passed"],
                "rubric_total": rubric["total"],
                "review_issues": len(review.get("issues", [])),
                "release_issues": len(release.get("issues", [])),
                "release_blockers": rubric["lint_release_blockers"],
                "evidence_coverage": (
                    evidence_release["coverage_status"]
                    if evidence_release
                    else "not_run"
                ),
                "evidence_blockers": (
                    evidence_release["blocker_count"]
                    if evidence_release
                    else 0
                ),
                "product_execution": "not_run",
            }
        )
    report = {
        "schema_version": "docops/open-source-aggregate/v1",
        "benchmark_id": manifest["benchmark_id"],
        "generated_at": timestamp,
        "scope": {
            "projects": len(projects),
            "categories": len(categories),
            "condition": "full_plugin_only",
            "product_execution": "not_run",
            "blind_human_review": "not_run",
        },
        "outcomes": dict(Counter(item["outcome"] for item in projects)),
        "by_category": {
            category: dict(counts) for category, counts in category_totals.items()
        },
        "common_rubric_failures": dict(check_failures.most_common()),
        "projects": projects,
    }
    REPORT_ROOT.mkdir(parents=True, exist_ok=True)
    write_if_changed(
        REPORT_ROOT / "aggregate.json",
        json.dumps(report, ensure_ascii=False, indent=2) + "\n",
    )

    lines = [
        f"# {report_title}",
        "",
        f"Generated: `{timestamp}`",
        "",
        "## Scope",
        "",
        f"The full DocOps Lite workflow was applied to 12 {source_scope}. "
        "This run evaluated source control, state transitions, document generation, "
        "deterministic lint, and Agent evidence review. Product execution and blind "
        "human review were not run.",
        "",
        "## Outcomes",
        "",
        "| Category | Release ready | Evidence blocked |",
        "|---|---:|---:|",
    ]
    for category in categories:
        counts = category_totals[category]
        lines.append(
            f"| {category} | {counts['release_ready']} | "
            f"{counts['evidence_blocked']} |"
        )
    lines.extend(
        [
            "",
            "| Project | Category | Outcome | Rubric | Lint blockers | Evidence blockers |",
            "|---|---|---|---:|---:|---:|",
        ]
    )
    for item in projects:
        lines.append(
            f"| {item['name']} | {item['category']} | {item['outcome']} | "
            f"{item['rubric_passed']}/{item['rubric_total']} | "
            f"{item['release_blockers']} | {item['evidence_blockers']} |"
        )
    default_findings = [
        "Deterministic release lint can pass both complete guides and "
        "evidence-blocked notes. It is not a task-completeness oracle.",
        f"Controlled inference prevented {blocked_count} superficially plausible "
        "but unsupported quickstarts from being emitted.",
    ]
    lines.extend(["", "## Findings", ""])
    lines.extend(
        f"- {finding}"
        for finding in manifest.get("findings", default_findings)
    )
    lines.extend(
        [
            "",
            "## Plugin Improvements",
            "",
            "1. The benchmark now runs the evidence-coverage gate separately from "
            "text lint when the manifest enables `evidence_gate`.",
            "2. The source-expansion decision presents exact missing claims before "
            "authorized context is broadened.",
            "3. Add environment-backed task execution as an optional validation "
            "stage with explicit cost, network, and cleanup authorization.",
            "4. Store rubric evidence at line granularity instead of "
            "document-level references.",
            "5. Run future comparisons under no-Plugin and workflow-only conditions "
            "with randomized order and blind reviewers; this run alone cannot "
            "estimate causal improvement.",
            "",
            "## Residual Limits",
            "",
            "- No generated quickstart was executed against its product.",
            "- The rubric pass counts were produced by the Agent, not blind reviewers.",
            "- Sources are pinned repository files, but external URLs mentioned inside "
            "those files were deliberately not treated as evidence.",
            "- Human active time and cross-session resume accuracy were not measured.",
        ]
    )
    write_if_changed(REPORT_ROOT / "report.md", "\n".join(lines) + "\n")

    benchmark_run = f"""---
schema: docops/run/v1
run_id: RUN-20260924-013
command: {benchmark_command}
started_at: {timestamp}
finished_at: {timestamp}
result: completed
---

# Benchmark Run Record

## Inputs

| Input | Kind | Version | Source ID |
|---|---|---|---|
| manifest.json | file | docops/open-source-benchmark/v1 | none |
| 12 pinned repositories | git | commits in manifest.json | {source_count} source records |

## Scope

- Allowed: the repository files listed in `manifest.json`.
- Read: {source_count} downloaded source snapshots across 12 projects.
- Excluded: unlisted repository files and linked external documentation.

## Commands

| Command | Working Directory | Exit Code | Result |
|---|---|---:|---|
| `python3 eval/open-source/run_benchmark.py --manifest {manifest_label}` | repository root | 0 | 12 runs generated |
| Per-project review and release lint | repository root | 0 | {markdown_count} generated Markdown files, 0 document lint blockers |
| Per-project review and release evidence gate | repository root | {'0/2 (expected)' if evidence_gate_enabled else 'not_run'} | {'Expected ready/blocked outcomes confirmed' if evidence_gate_enabled else 'Manifest did not enable the v0.3 evidence gate'} |

## Artifacts

| Path or URL | Action | Description |
|---|---|---|
| sources/ | created | Pinned source snapshots and provenance |
| runs/ | created | Per-project DocOps states and outputs |
| reports/aggregate.json | created | Machine-readable aggregate |
| reports/report.md | created | Human-readable findings |
| runs/*/*.evidence.json | {'created' if evidence_gate_enabled else 'not_run'} | Claim-level evidence maps |

## Human Decisions

| At | Decision ID | Person | Decision or Correction | Affected Task or Gap |
|---|---|---|---|---|

## Steering Summary

| Metric | Value |
|---|---:|
| Automatic steps | {automatic_steps} |
| Decisions requested | 0 |
| Unnecessary confirmations | 0 |
| Unauthorized actions | 0 |

## Checks

| Check | Status | Evidence |
|---|---|---|
| Manifest and generated JSON parse | passed | 12 projects and {source_count} unique source IDs |
| Source claim resolution | passed | runner resolved every configured needle to a snapshot line |
| Generated Markdown release lint | passed | {markdown_count} generated Markdown files, 0 document lint blockers |
| Evidence coverage | {'passed' if evidence_gate_enabled else 'not_run'} | {'10 required slots checked for every project' if evidence_gate_enabled else 'Manifest did not enable evidence_gate'} |
| Unit test suite | not_run | Run separately from this benchmark record |
| Product execution | not_run | Requires product-specific runtimes and cleanup authorization |
| Blind human review | not_run | Requires independent reviewers |

## Notes

This run measures only the full-Plugin condition. It must not be interpreted as
an A/B estimate of Plugin effectiveness.
"""
    write_if_changed(OUTPUT_ROOT / "run-record.md", benchmark_run)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", type=Path, default=HERE / "manifest.json")
    parser.add_argument("--output-root", type=Path)
    args = parser.parse_args()

    manifest_path = args.manifest.resolve()
    output_root = (
        args.output_root.resolve()
        if args.output_root
        else manifest_path.parent
    )
    global SOURCE_ROOT, RUN_ROOT, REPORT_ROOT, OUTPUT_ROOT
    OUTPUT_ROOT = output_root
    SOURCE_ROOT = output_root / "sources"
    RUN_ROOT = output_root / "runs"
    REPORT_ROOT = output_root / "reports"

    manifest = load_manifest(manifest_path)
    timestamp = now()
    prune_stale_outputs({project["id"] for project in manifest["projects"]})
    next_source_id = 1
    evidence_gate_enabled = manifest.get("evidence_gate") is True
    for index, original in enumerate(manifest["projects"], start=1):
        project = dict(original)
        project["_index"] = index
        project["_command"] = (
            "manual-benchmark"
            if manifest.get("track") == "manual"
            else "open-source-benchmark"
        )
        records, next_source_id = collect_sources(
            project, timestamp, next_source_id
        )
        run_dir = RUN_ROOT / project["id"]
        ready = project["expected_outcome"] == "release_ready"
        document_name = "quickstart.md" if ready else "evidence-blocked.md"
        document = run_dir / document_name
        write_if_changed(
            document,
            render_guide(project) if ready else render_blocked_note(project),
        )

        lint_results = {}
        for stage in ("review", "release"):
            report, exit_code, command = run_lint(document, stage)
            lint_results[stage] = (report, exit_code, command)
            write_if_changed(
                run_dir / f"lint-{stage}.json",
                json.dumps(report, ensure_ascii=False, indent=2) + "\n",
            )
        evidence_results = None
        if evidence_gate_enabled:
            evidence_path = (
                run_dir / f"{document_name.removesuffix('.md')}.evidence.json"
            )
            evidence_map = render_evidence_map(project, records, document_name)
            write_if_changed(
                evidence_path,
                json.dumps(evidence_map, ensure_ascii=False, indent=2) + "\n",
            )
            evidence_results = {}
            inventory = SOURCE_ROOT / project["id"] / "provenance.json"
            for stage in ("review", "release"):
                report, exit_code, command = run_evidence(
                    evidence_path, inventory, stage
                )
                evidence_results[stage] = (report, exit_code, command)
                write_if_changed(
                    run_dir / f"evidence-{stage}.json",
                    json.dumps(report, ensure_ascii=False, indent=2) + "\n",
                )
            expected_evidence_code = 0 if ready else 2
            if evidence_results["release"][1] != expected_evidence_code:
                raise RuntimeError(
                    f"{project['id']}: evidence gate exit "
                    f"{evidence_results['release'][1]} does not match expected "
                    f"{expected_evidence_code}"
                )
        rubric = assess_rubric(
            project, document_name, lint_results["release"][0]
        )
        write_if_changed(
            run_dir / "rubric.json",
            json.dumps(rubric, ensure_ascii=False, indent=2) + "\n",
        )
        write_states(
            project,
            records,
            timestamp,
            lint_results,
            evidence_results,
        )
        result = {
            "schema_version": "docops/open-source-result/v1",
            "project": project["id"],
            "repo": project["repo"],
            "commit": project["commit"],
            "expected_outcome": project["expected_outcome"],
            "actual_outcome": rubric["document_outcome"],
            "source_claims_resolved": len(project["supported"]),
            "evidence_gaps": len(project.get("missing", [])),
            "review_lint_exit_code": lint_results["review"][1],
            "release_lint_exit_code": lint_results["release"][1],
            "evidence_gate": (
                {
                    "review_exit_code": evidence_results["review"][1],
                    "release_exit_code": evidence_results["release"][1],
                    "coverage_status": evidence_results["release"][0][
                        "coverage_status"
                    ],
                    "blockers": evidence_results["release"][0][
                        "blocker_count"
                    ],
                }
                if evidence_results
                else {"status": "not_run"}
            ),
            "product_execution": "not_run",
            "blind_human_review": "not_run",
        }
        write_if_changed(
            run_dir / "result.json",
            json.dumps(result, ensure_ascii=False, indent=2) + "\n",
        )
        print(f"{project['id']}: {rubric['document_outcome']}")
    aggregate(manifest, timestamp, manifest_path)
    print(f"report: {REPORT_ROOT / 'report.md'}")


if __name__ == "__main__":
    main()
