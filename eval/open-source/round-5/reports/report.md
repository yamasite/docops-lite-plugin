# Open-Source Benchmark Report

Generated: `2026-09-24T08:34:54Z`

## Scope

The full DocOps Lite workflow was applied to 12 pinned repositories. This run evaluated source control, state transitions, document generation, deterministic lint, and Agent evidence review. Product execution and blind human review were not run.

## Outcomes

| Category | Release ready | Evidence blocked |
|---|---:|---:|
| documentation-framework | 3 | 0 |
| build-tool | 2 | 0 |
| package-manager | 1 | 0 |
| api-tool | 2 | 1 |
| testing-tool | 2 | 1 |

| Project | Category | Outcome | Rubric | Lint blockers | Evidence blockers |
|---|---|---|---:|---:|---:|
| Docusaurus | documentation-framework | release_ready | 14/16 | 0 | 0 |
| MkDocs | documentation-framework | release_ready | 14/16 | 0 | 0 |
| Sphinx | documentation-framework | release_ready | 14/16 | 0 | 0 |
| Bazel | build-tool | release_ready | 14/16 | 0 | 0 |
| Meson | build-tool | release_ready | 14/16 | 0 | 0 |
| uv | package-manager | release_ready | 14/16 | 0 | 0 |
| OpenAPI Generator | api-tool | release_ready | 14/16 | 0 | 0 |
| Bruno | api-tool | release_ready | 14/16 | 0 | 0 |
| HTTPie CLI | api-tool | evidence_blocked | 6/16 | 0 | 4 |
| Playwright | testing-tool | release_ready | 14/16 | 0 | 0 |
| Vitest | testing-tool | release_ready | 14/16 | 0 | 0 |
| Locust | testing-tool | evidence_blocked | 6/16 | 0 | 2 |

## Findings

- Repository-local tutorials materially improve claim-level evidence coverage compared with root README files alone.
- High documentation maturity does not guarantee a complete autonomous path when installation or a concrete target remains external.
- The evidence gate separates complete guides from structurally valid evidence-boundary notes while product execution remains not_run.
- Mutable package tags and container tags remain explicit reproducibility limits even when the documented first-success path is complete.

## Plugin Improvements

1. The benchmark now runs the evidence-coverage gate separately from text lint when the manifest enables `evidence_gate`.
2. The source-expansion decision presents exact missing claims before authorized context is broadened.
3. Add environment-backed task execution as an optional validation stage with explicit cost, network, and cleanup authorization.
4. Store rubric evidence at line granularity instead of document-level references.
5. Run future comparisons under no-Plugin and workflow-only conditions with randomized order and blind reviewers; this run alone cannot estimate causal improvement.

## Residual Limits

- No generated quickstart was executed against its product.
- The rubric pass counts were produced by the Agent, not blind reviewers.
- Sources are pinned repository files, but external URLs mentioned inside those files were deliberately not treated as evidence.
- Human active time and cross-session resume accuracy were not measured.
