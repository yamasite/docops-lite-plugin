# Open-Source Benchmark Report

Generated: `2026-09-24T06:24:16Z`

## Scope

The full DocOps Lite workflow was applied to 12 pinned repositories. This run evaluated source control, state transitions, document generation, deterministic lint, and Agent evidence review. Product execution and blind human review were not run.

## Outcomes

| Category | Release ready | Evidence blocked |
|---|---:|---:|
| api-cloud-service | 2 | 2 |
| runtime-library | 1 | 3 |
| cloud-product-analog | 4 | 0 |

| Project | Category | Outcome | Rubric | Release blockers |
|---|---|---|---:|---:|
| Supabase | api-cloud-service | evidence_blocked | 6/16 | 0 |
| Appwrite | api-cloud-service | release_ready | 14/16 | 0 |
| Hasura GraphQL Engine | api-cloud-service | evidence_blocked | 6/16 | 0 |
| PocketBase | api-cloud-service | release_ready | 14/16 | 0 |
| Three.js | runtime-library | evidence_blocked | 6/16 | 0 |
| Babylon.js | runtime-library | evidence_blocked | 6/16 | 0 |
| React Native | runtime-library | evidence_blocked | 6/16 | 0 |
| FFmpeg | runtime-library | release_ready | 14/16 | 0 |
| LiveKit | cloud-product-analog | release_ready | 14/16 | 0 |
| Apache APISIX | cloud-product-analog | release_ready | 14/16 | 0 |
| OpenSearch | cloud-product-analog | release_ready | 14/16 | 0 |
| MinIO | cloud-product-analog | release_ready | 14/16 | 0 |

## Findings

- Deterministic release lint can pass both complete guides and evidence-blocked notes; it is not a task-completeness oracle.
- Runtime-library root READMEs were the weakest source class for a standalone first-success task. FFmpeg became release-ready because its repository also contains pinned installation and CLI reference files.
- Cloud-product analogs supplied the most complete local operational paths, but remote-script execution, development credentials, licensing, and maintenance status required explicit safety boundaries.
- Controlled inference prevented five superficially plausible but unsupported quickstarts from being emitted.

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
