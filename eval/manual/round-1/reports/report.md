# Manual-Grade Benchmark Report

Generated: `2026-09-24T09:39:24Z`

## Scope

The full DocOps Lite workflow was applied to 12 pinned official manual repositories. This run evaluated source control, state transitions, document generation, deterministic lint, and Agent evidence review. Product execution and blind human review were not run.

## Outcomes

| Category | Release ready | Evidence blocked |
|---|---:|---:|
| language-manual | 0 | 1 |
| web-framework-manual | 0 | 3 |
| frontend-framework-manual | 0 | 1 |
| frontend-tooling-manual | 0 | 1 |
| operations-manual | 0 | 2 |
| observability-manual | 0 | 1 |
| game-engine-manual | 0 | 1 |
| database-manual | 0 | 1 |
| machine-learning-manual | 0 | 1 |

| Project | Category | Outcome | Rubric | Lint blockers | Evidence blockers |
|---|---|---|---:|---:|---:|
| The Rust Programming Language | language-manual | evidence_blocked | 6/16 | 0 | 3 |
| Django Documentation | web-framework-manual | evidence_blocked | 6/16 | 0 | 3 |
| Flask Documentation | web-framework-manual | evidence_blocked | 6/16 | 0 | 1 |
| FastAPI Documentation | web-framework-manual | evidence_blocked | 6/16 | 0 | 3 |
| Vue Documentation | frontend-framework-manual | evidence_blocked | 6/16 | 0 | 4 |
| Vite Documentation | frontend-tooling-manual | evidence_blocked | 6/16 | 0 | 3 |
| Kubernetes Documentation | operations-manual | evidence_blocked | 6/16 | 0 | 1 |
| Helm Documentation | operations-manual | evidence_blocked | 6/16 | 0 | 1 |
| Prometheus Documentation | observability-manual | evidence_blocked | 6/16 | 0 | 5 |
| Godot Documentation | game-engine-manual | evidence_blocked | 6/16 | 0 | 3 |
| PostgreSQL Manual | database-manual | evidence_blocked | 6/16 | 0 | 1 |
| Transformers Documentation | machine-learning-manual | evidence_blocked | 6/16 | 0 | 1 |

## Findings

- This track admits multi-chapter official manuals, not repository landing pages.
- README files cannot support operational evidence slots.
- Manual eligibility and ten-slot evidence completeness are separate gates.
- Product execution and blind human review remain not_run.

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
