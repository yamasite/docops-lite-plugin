---
schema: docops/run/v1
run_id: RUN-20260924-013
command: open-source-benchmark
started_at: 2026-09-24T06:23:28Z
finished_at: 2026-09-24T06:23:28Z
result: completed
---

# Benchmark Run Record

## Inputs

| Input | Kind | Version | Source ID |
|---|---|---|---|
| manifest.json | file | docops/open-source-benchmark/v1 | none |
| 12 pinned repositories | git | commits in manifest.json | 31 source records |

## Scope

- Allowed: the repository files listed in `manifest.json`.
- Read: 27 downloaded source snapshots across 12 projects.
- Excluded: unlisted repository files and linked external documentation.

## Commands

| Command | Working Directory | Exit Code | Result |
|---|---|---:|---|
| `python3 eval/open-source/run_benchmark.py` | repository root | 0 | 12 runs generated |
| `python3 scripts/docops_lint.py --input eval/open-source/runs --publish-target public --stage release --format json` | repository root | 0 | 84 Markdown files, 0 issues |
| `uv run --with pytest pytest -q scripts/test_docops_lint.py` | repository root | 0 | 31 tests passed |

## Artifacts

| Path or URL | Action | Description |
|---|---|---|
| sources/ | created | Pinned source snapshots and provenance |
| runs/ | created | Per-project DocOps states and outputs |
| reports/aggregate.json | created | Machine-readable aggregate |
| reports/report.md | created | Human-readable findings |

## Human Decisions

| At | Decision ID | Person | Decision or Correction | Affected Task or Gap |
|---|---|---|---|---|

## Steering Summary

| Metric | Value |
|---|---:|
| Automatic steps | 48 |
| Decisions requested | 0 |
| Unnecessary confirmations | 0 |
| Unauthorized actions | 0 |

## Checks

| Check | Status | Evidence |
|---|---|---|
| Manifest and generated JSON parse | passed | 12 projects and 31 unique source IDs |
| Source claim resolution | passed | runner resolved every configured needle to a snapshot line |
| Generated Markdown release lint | passed | 84 files, 0 issues |
| Lint unit tests | passed | 31 tests |
| Product execution | not_run | Requires product-specific runtimes and cleanup authorization |
| Blind human review | not_run | Requires independent reviewers |

## Notes

This run measures only the full-Plugin condition. It must not be interpreted as
an A/B estimate of Plugin effectiveness.
