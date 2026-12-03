# Open-Source Benchmark Report

Generated: `2026-09-24T08:56:06Z`

## Scope

The full DocOps Lite workflow was applied to 12 pinned repositories. This run evaluated source control, state transitions, document generation, deterministic lint, and Agent evidence review. Product execution and blind human review were not run.

## Outcomes

| Category | Release ready | Evidence blocked |
|---|---:|---:|
| developer-cli | 0 | 12 |

| Project | Category | Outcome | Rubric | Lint blockers | Evidence blockers |
|---|---|---|---:|---:|---:|
| GitHub CLI | developer-cli | evidence_blocked | 6/16 | 0 | 9 |
| bat | developer-cli | evidence_blocked | 6/16 | 0 | 9 |
| ripgrep | developer-cli | evidence_blocked | 6/16 | 0 | 9 |
| fzf | developer-cli | evidence_blocked | 6/16 | 0 | 9 |
| jq | developer-cli | evidence_blocked | 6/16 | 0 | 9 |
| zoxide | developer-cli | evidence_blocked | 6/16 | 0 | 9 |
| eza | developer-cli | evidence_blocked | 6/16 | 0 | 9 |
| Nushell | developer-cli | evidence_blocked | 6/16 | 0 | 9 |
| fish shell | developer-cli | evidence_blocked | 6/16 | 0 | 9 |
| Helix | developer-cli | evidence_blocked | 6/16 | 0 | 9 |
| tmux | developer-cli | evidence_blocked | 6/16 | 0 | 9 |
| curl | developer-cli | evidence_blocked | 6/16 | 0 | 9 |

## Findings

- This breadth round samples terminal, shell, editor, transfer, and data-processing tools without treating project popularity as evidence completeness.
- Root overviews often identify the product but delegate installation or first-use details to external documentation.
- Selected repository-local install or build files were included when their conventional paths were found, but partial commands do not satisfy all ten claim-level evidence slots.
- A blocked outcome preserves the evidence boundary and does not imply that the product itself is unusable.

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
