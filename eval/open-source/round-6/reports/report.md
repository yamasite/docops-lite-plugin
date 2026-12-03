# Open-Source Benchmark Report

Generated: `2026-09-24T08:43:16Z`

## Scope

The full DocOps Lite workflow was applied to 12 pinned repositories. This run evaluated source control, state transitions, document generation, deterministic lint, and Agent evidence review. Product execution and blind human review were not run.

## Outcomes

| Category | Release ready | Evidence blocked |
|---|---:|---:|
| language-runtime | 7 | 5 |

| Project | Category | Outcome | Rubric | Lint blockers | Evidence blockers |
|---|---|---|---:|---:|---:|
| Rust | language-runtime | release_ready | 14/16 | 0 | 0 |
| Go | language-runtime | evidence_blocked | 6/16 | 0 | 7 |
| CPython | language-runtime | evidence_blocked | 6/16 | 0 | 4 |
| Node.js | language-runtime | release_ready | 14/16 | 0 | 0 |
| Deno | language-runtime | release_ready | 14/16 | 0 | 0 |
| Bun | language-runtime | release_ready | 14/16 | 0 | 0 |
| Crystal | language-runtime | evidence_blocked | 6/16 | 0 | 7 |
| Ruby | language-runtime | release_ready | 14/16 | 0 | 0 |
| PHP | language-runtime | release_ready | 14/16 | 0 | 0 |
| OpenJDK | language-runtime | release_ready | 14/16 | 0 | 0 |
| Swift | language-runtime | evidence_blocked | 6/16 | 0 | 3 |
| Elixir | language-runtime | evidence_blocked | 6/16 | 0 | 3 |

## Findings

- Language runtime repositories vary sharply between complete source-build procedures and root files that delegate installation externally.
- A repository-local build guide can support a first-success path even when compilation is expensive, provided dependencies, commands, and verification are explicit.
- Mutable installation scripts remain a reproducibility limitation even when the documented runtime smoke test is complete.
- Toolchain bootstrapping and platform-specific dependencies are common evidence gaps for compiler repositories.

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
