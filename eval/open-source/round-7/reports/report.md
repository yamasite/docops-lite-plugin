# Open-Source Benchmark Report

Generated: `2026-09-24T08:46:52Z`

## Scope

The full DocOps Lite workflow was applied to 12 pinned repositories. This run evaluated source control, state transitions, document generation, deterministic lint, and Agent evidence review. Product execution and blind human review were not run.

## Outcomes

| Category | Release ready | Evidence blocked |
|---|---:|---:|
| web-framework | 1 | 11 |

| Project | Category | Outcome | Rubric | Lint blockers | Evidence blockers |
|---|---|---|---:|---:|---:|
| React | web-framework | evidence_blocked | 6/16 | 0 | 6 |
| Vue | web-framework | evidence_blocked | 6/16 | 0 | 8 |
| Angular | web-framework | evidence_blocked | 6/16 | 0 | 4 |
| Svelte | web-framework | evidence_blocked | 6/16 | 0 | 8 |
| Next.js | web-framework | evidence_blocked | 6/16 | 0 | 8 |
| Nuxt | web-framework | evidence_blocked | 6/16 | 0 | 4 |
| Astro | web-framework | evidence_blocked | 6/16 | 0 | 5 |
| Vite | web-framework | evidence_blocked | 6/16 | 0 | 7 |
| React Router | web-framework | evidence_blocked | 6/16 | 0 | 7 |
| Qwik | web-framework | evidence_blocked | 6/16 | 0 | 6 |
| Solid | web-framework | evidence_blocked | 6/16 | 0 | 4 |
| HTMX | web-framework | release_ready | 14/16 | 0 | 0 |

## Findings

- Popular web frameworks commonly delegate their user quickstart to separately deployed documentation sites.
- A scaffold command alone does not establish required runtime versions, non-interactive inputs, an observable success signal, or safe retry behavior.
- Repository contributor instructions can form a complete local first-success path when they include dependency installation, a server command, and a concrete local URL.
- Framework popularity is not a reliable proxy for repository-local evidence completeness.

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
