# Open-Source Benchmark Report

Generated: `2026-09-24T06:23:28Z`

## Scope

The full DocOps Lite workflow was applied to 12 pinned repositories. This run evaluated source control, state transitions, document generation, deterministic lint, and Agent evidence review. Product execution and blind human review were not run.

## Outcomes

| Category | Release ready | Evidence blocked |
|---|---:|---:|
| agent-framework | 0 | 5 |
| data-platform | 1 | 1 |
| workflow-orchestration | 1 | 1 |
| observability | 1 | 1 |
| developer-platform | 1 | 0 |

| Project | Category | Outcome | Rubric | Release blockers |
|---|---|---|---:|---:|
| LangChain | agent-framework | evidence_blocked | 6/16 | 0 |
| LangGraph | agent-framework | evidence_blocked | 6/16 | 0 |
| Deep Agents | agent-framework | evidence_blocked | 6/16 | 0 |
| LlamaIndex | agent-framework | evidence_blocked | 6/16 | 0 |
| Haystack | agent-framework | evidence_blocked | 6/16 | 0 |
| Qdrant | data-platform | release_ready | 14/16 | 0 |
| ClickHouse | data-platform | evidence_blocked | 6/16 | 0 |
| Temporal | workflow-orchestration | release_ready | 14/16 | 0 |
| Apache Airflow | workflow-orchestration | evidence_blocked | 6/16 | 0 |
| Grafana | observability | release_ready | 14/16 | 0 |
| OpenTelemetry Collector | observability | evidence_blocked | 6/16 | 0 |
| Backstage | developer-platform | release_ready | 14/16 | 0 |

## Findings

- AI framework READMEs commonly show an attractive code fragment without fully specifying provider packages, credentials, concrete inputs, and expected output.
- Airflow demonstrates that two files at the same commit can still conflict on the version used by their installation examples; commit pinning alone does not remove source conflicts.
- Qdrant, Temporal, Grafana, and Backstage contain enough pinned operational evidence for a local first-success guide.
- Lifecycle and safety facts matter: Deep Agents exposes tool-boundary risk, while Grafana and Qdrant require explicit development-only security limits.
- Deterministic release lint found no blockers in the evidence-boundary notes, confirming that semantic evidence coverage requires a separate gate.

## Plugin Improvements

1. Add an evidence-coverage gate separate from text lint. Required document slots should resolve to source claims before `release_ready`.
2. Add a source-expansion decision that presents the exact missing claims and candidate official pages before broadening context.
3. Add environment-backed task execution as an optional validation stage with explicit cost, network, and cleanup authorization.
4. Store rubric evidence at heading or line granularity instead of document-level references.
5. Run future comparisons under no-Plugin and workflow-only conditions with randomized order and blind reviewers; this run alone cannot estimate causal improvement.

## Residual Limits

- No generated quickstart was executed against its product.
- The rubric pass counts were produced by the Agent, not blind reviewers.
- Sources are pinned repository files, but external URLs mentioned inside those files were deliberately not treated as evidence.
- Human active time and cross-session resume accuracy were not measured.
