---
schema: docops/run/v1
run_id: RUN-20260924-013
command: open-source-benchmark
started_at: 2026-09-24T08:54:14Z
finished_at: 2026-09-24T08:54:14Z
result: completed
---

# Benchmark Run Record

## Inputs

| Input | Kind | Version | Source ID |
|---|---|---|---|
| manifest.json | file | docops/open-source-benchmark/v1 | none |
| 12 pinned repositories | git | commits in manifest.json | 24 source records |

## Scope

- Allowed: the repository files listed in `manifest.json`.
- Read: 24 downloaded source snapshots across 12 projects.
- Excluded: unlisted repository files and linked external documentation.

## Commands

| Command | Working Directory | Exit Code | Result |
|---|---|---:|---|
| `python3 eval/open-source/run_benchmark.py --manifest eval/open-source/round-12/manifest.json` | repository root | 0 | 12 runs generated |
| Per-project review and release lint | repository root | 0 | 84 generated Markdown files, 0 document lint blockers |
| Per-project review and release evidence gate | repository root | 0/2 (expected) | Expected ready/blocked outcomes confirmed |

## Artifacts

| Path or URL | Action | Description |
|---|---|---|
| sources/ | created | Pinned source snapshots and provenance |
| runs/ | created | Per-project DocOps states and outputs |
| reports/aggregate.json | created | Machine-readable aggregate |
| reports/report.md | created | Human-readable findings |
| runs/*/*.evidence.json | created | Claim-level evidence maps |

## Human Decisions

| At | Decision ID | Person | Decision or Correction | Affected Task or Gap |
|---|---|---|---|---|

## Steering Summary

| Metric | Value |
|---|---:|
| Automatic steps | 36 |
| Decisions requested | 0 |
| Unnecessary confirmations | 0 |
| Unauthorized actions | 0 |

## Checks

| Check | Status | Evidence |
|---|---|---|
| Manifest and generated JSON parse | passed | 12 projects and 24 unique source IDs |
| Source claim resolution | passed | runner resolved every configured needle to a snapshot line |
| Generated Markdown release lint | passed | 84 generated Markdown files, 0 document lint blockers |
| Evidence coverage | passed | 10 required slots checked for every project |
| Unit test suite | not_run | Run separately from this benchmark record |
| Product execution | not_run | Requires product-specific runtimes and cleanup authorization |
| Blind human review | not_run | Requires independent reviewers |

## Notes

This run measures only the full-Plugin condition. It must not be interpreted as
an A/B estimate of Plugin effectiveness.
