#!/usr/bin/env python3
"""Combine independently generated open-source benchmark round reports."""

from __future__ import annotations

import json
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


HERE = Path(__file__).resolve().parent
ROUND_REPORTS = [
    ("round-1", HERE / "reports" / "aggregate.json"),
    *[
        (
            f"round-{round_number}",
            HERE / f"round-{round_number}" / "reports" / "aggregate.json",
        )
        for round_number in range(2, 15)
    ],
]


def load(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if value.get("schema_version") != "docops/open-source-aggregate/v1":
        raise ValueError(f"unsupported report: {path}")
    return value


def main() -> None:
    generated_at = (
        datetime.now(timezone.utc)
        .replace(microsecond=0)
        .isoformat()
        .replace("+00:00", "Z")
    )
    rounds = []
    projects = []
    outcomes: Counter[str] = Counter()
    by_category: dict[str, Counter[str]] = defaultdict(Counter)

    for round_id, path in ROUND_REPORTS:
        report = load(path)
        round_outcomes = Counter(report["outcomes"])
        rounds.append(
            {
                "id": round_id,
                "benchmark_id": report["benchmark_id"],
                "projects": report["scope"]["projects"],
                "outcomes": dict(round_outcomes),
            }
        )
        outcomes.update(round_outcomes)
        for project in report["projects"]:
            item = dict(project)
            item["round"] = round_id
            projects.append(item)
            by_category[item["category"]][item["outcome"]] += 1

    combined = {
        "schema_version": "docops/open-source-combined/v1",
        "generated_at": generated_at,
        "scope": {
            "rounds": len(rounds),
            "projects": len(projects),
            "condition": "full_plugin_only",
            "product_execution": "not_run",
            "blind_human_review": "not_run",
        },
        "outcomes": dict(outcomes),
        "rounds": rounds,
        "by_category": {
            category: dict(counts) for category, counts in by_category.items()
        },
        "projects": projects,
    }
    json_path = HERE / "reports" / "all-rounds.json"
    json_path.write_text(
        json.dumps(combined, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    lines = [
        "# Open-Source Entry-Document Benchmark: All Rounds",
        "",
        f"Generated: `{generated_at}`",
        "",
        "## Coverage",
        "",
        "| Round | Projects | Release ready | Evidence blocked |",
        "|---|---:|---:|---:|",
    ]
    for item in rounds:
        lines.append(
            f"| {item['id']} | {item['projects']} | "
            f"{item['outcomes'].get('release_ready', 0)} | "
            f"{item['outcomes'].get('evidence_blocked', 0)} |"
        )
    lines.extend(
        [
            f"| Total | {len(projects)} | "
            f"{outcomes['release_ready']} | {outcomes['evidence_blocked']} |",
            "",
            "## Category Results",
            "",
            "| Category | Projects | Release ready | Evidence blocked |",
            "|---|---:|---:|---:|",
        ]
    )
    for category, counts in by_category.items():
        total = sum(counts.values())
        lines.append(
            f"| {category} | {total} | {counts['release_ready']} | "
            f"{counts['evidence_blocked']} |"
        )
    lines.extend(
        [
            "",
            "## Cross-Round Findings",
            "",
            (
                "- These 168 samples are entry-document cases, primarily README "
                "and short repository-local setup pages; they are not 168 manuals."
            ),
            (
                "- Repository-level documentation quality varies more by task "
                "than by project popularity."
            ),
            (
                "- AI framework introductions frequently omit provider setup, "
                "credentials, concrete inputs, or expected output needed for "
                "autonomous execution."
            ),
            (
                "- Game-engine repositories frequently delegate first-project "
                "setup to external sites, wikis, or editor workflows that are "
                "outside the pinned repository evidence boundary."
            ),
            (
                "- Public source availability is not an open-source license "
                "guarantee; license restrictions must be checked before "
                "corpus inclusion."
            ),
            (
                "- Operational projects expose evidence requirements beyond "
                "commands: credentials, host privileges, persistent state, "
                "ports, and cleanup must all be supported before a runnable "
                "guide is safe."
            ),
            (
                "- Repository-local tutorials produce substantially stronger "
                "coverage than root README files, but mature projects can "
                "still omit a repository-local installation path or concrete "
                "execution target."
            ),
            (
                "- Breadth rounds across databases, cloud-native "
                "infrastructure, machine learning, developer tools, delivery "
                "platforms, security, and multimedia found that setup "
                "commands alone rarely document recovery, idempotency, retry "
                "limits, and termination together."
            ),
            (
                "- Pinning a commit preserves evidence but does not resolve "
                "conflicts between files at that commit."
            ),
            (
                "- Text lint remained clean for evidence-blocked notes, "
                "reinforcing the need for a separate evidence-coverage gate."
            ),
            "",
            (
                "Product execution and blind human review remain pending and "
                "must be reported separately from these source-constrained "
                "results."
            ),
        ]
    )
    (HERE / "reports" / "all-rounds.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )
    print(
        f"{len(projects)} projects: "
        f"{outcomes['release_ready']} release_ready, "
        f"{outcomes['evidence_blocked']} evidence_blocked"
    )


if __name__ == "__main__":
    main()
