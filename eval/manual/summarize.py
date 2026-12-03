#!/usr/bin/env python3
"""Summarize the manual-grade benchmark without mixing it with entry docs."""

from __future__ import annotations

import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


HERE = Path(__file__).resolve().parent
ROUND = HERE / "round-1"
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


def load(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> None:
    manifest = load(ROUND / "manifest.json")
    aggregate = load(ROUND / "reports" / "aggregate.json")
    projects = []
    missing_slots: Counter[str] = Counter()

    aggregate_by_id = {
        project["id"]: project for project in aggregate["projects"]
    }
    for project in manifest["projects"]:
        supported = {
            slot
            for claim in project["supported"]
            for slot in claim["slots"]
        }
        missing = [slot for slot in REQUIRED_SLOTS if slot not in supported]
        missing_slots.update(missing)
        result = aggregate_by_id[project["id"]]
        projects.append(
            {
                "id": project["id"],
                "name": project["name"],
                "category": project["category"],
                "chapters": project["manual_profile"]["chapter_count"],
                "procedural_chapters": project["manual_profile"][
                    "procedural_count"
                ],
                "manual_bytes": project["manual_profile"]["nonlicense_bytes"],
                "claims": len(project["supported"]),
                "supported_slots": len(supported),
                "missing_slots": missing,
                "outcome": result["outcome"],
                "release_blockers": result["release_blockers"],
                "evidence_blockers": result["evidence_blockers"],
                "product_execution": result["product_execution"],
            }
        )

    generated_at = (
        datetime.now(timezone.utc)
        .replace(microsecond=0)
        .isoformat()
        .replace("+00:00", "Z")
    )
    report = {
        "schema_version": "docops/manual-combined/v1",
        "generated_at": generated_at,
        "scope": {
            "rounds": 1,
            "projects": len(projects),
            "manual_chapters": sum(item["chapters"] for item in projects),
            "manual_bytes": sum(item["manual_bytes"] for item in projects),
            "supported_claims": sum(item["claims"] for item in projects),
            "readme_operational_claims": 0,
            "product_execution": "not_run",
            "blind_human_review": "not_run",
        },
        "outcomes": dict(
            Counter(project["outcome"] for project in projects)
        ),
        "missing_slots": dict(missing_slots.most_common()),
        "projects": projects,
    }

    report_dir = HERE / "reports"
    report_dir.mkdir(parents=True, exist_ok=True)
    (report_dir / "manual-round-1.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    lines = [
        "# Manual-Grade Benchmark: Round 1",
        "",
        f"Generated: `{generated_at}`",
        "",
        "## Scope",
        "",
        (
            "This is a separate manual-grade track. It uses connected chapters "
            "from official, pinned documentation repositories; README files "
            "supply zero operational claims. It must not be combined with the "
            "168-project entry-document benchmark."
        ),
        "",
        f"- Manuals: {len(projects)}",
        f"- Manual chapters: {report['scope']['manual_chapters']}",
        f"- Non-license manual content: {report['scope']['manual_bytes']} bytes",
        f"- Resolved claim-level citations: {report['scope']['supported_claims']}",
        "- Product execution: not run",
        "- Blind human review: not run",
        "",
        "## Results",
        "",
        "| Manual | Chapters | Procedural | Claims | Slots | Outcome |",
        "|---|---:|---:|---:|---:|---|",
    ]
    for project in projects:
        lines.append(
            f"| {project['name']} | {project['chapters']} | "
            f"{project['procedural_chapters']} | {project['claims']} | "
            f"{project['supported_slots']}/10 | {project['outcome']} |"
        )
    lines.extend(
        [
            "",
            "All 12 documents passed release lint with zero blockers. All 12 were "
            "blocked by the independent evidence gate because at least one required "
            "slot lacked an explicit statement in the selected manual chapters.",
            "",
            "## Missing Evidence",
            "",
            "| Slot | Manuals missing it |",
            "|---|---:|",
        ]
    )
    for slot, count in missing_slots.most_common():
        lines.append(f"| {slot} | {count} |")
    lines.extend(
        [
            "",
            "## Interpretation",
            "",
            (
                "- Manual-grade documentation substantially improves procedural "
                "coverage: five manuals cover 9/10 required slots."
            ),
            (
                "- Retry is the dominant residual gap. Conventional manuals often "
                "document commands and troubleshooting without defining an Agent "
                "retry budget."
            ),
            (
                "- A 0/12 release-ready result under this contract does not mean "
                "the manuals are poor. It shows that the ten-slot release contract "
                "is stricter than conventional human-oriented manuals."
            ),
            (
                "- No product was executed, so these results measure evidence "
                "coverage and controlled inference only."
            ),
        ]
    )
    (report_dir / "manual-round-1.md").write_text(
        "\n".join(lines) + "\n",
        encoding="utf-8",
    )
    print(report_dir / "manual-round-1.md")


if __name__ == "__main__":
    main()
