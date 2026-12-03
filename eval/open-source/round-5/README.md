# Open-Source Documentation Maturity Benchmark: Round 5

This round applies the source-constrained DocOps Lite task to 12 projects
selected as a high-documentation-maturity comparison group.

## Scope

| Area | Projects |
|---|---|
| Documentation frameworks | Docusaurus, MkDocs, Sphinx |
| Build and package tools | Bazel, Meson, uv |
| API tools | OpenAPI Generator, Bruno, HTTPie CLI |
| Testing tools | Playwright, Vitest, Locust |

Every project is fixed to an immutable commit. The corpus was screened against
the license files at that commit; code uses standard open-source licenses and
Docusaurus documentation uses CC-BY-4.0. Bruno's repository mentions paid
editions, but the pinned repository itself is covered by its MIT license.

## Evidence Rule

Only repository files listed in `manifest.json` may support a guide. This round
enables `evidence_gate`, so the runner creates a claim-level evidence map and
runs `scripts/docops_evidence.py` at review and release stages.

A `release_ready` guide must cover all ten required evidence slots. An
`evidence_blocked` note is expected to fail that coverage gate while still
passing structural Markdown lint. External pages linked from repository files
remain outside the evidence boundary.

## Run

```bash
python3 eval/open-source/run_benchmark.py \
  --manifest eval/open-source/round-5/manifest.json
python3 eval/open-source/summarize_rounds.py
```

The source-constrained result is 10 `release_ready` and 2
`evidence_blocked`. HTTPie lacks a repository-local installation procedure;
Locust lacks a concrete target service for its documented load test.

Product execution and blind human review remain `not_run`.
