# Open-Source Benchmark Report

Generated: `2026-09-24T08:54:13Z`

## Scope

The full DocOps Lite workflow was applied to 12 pinned repositories. This run evaluated source control, state transitions, document generation, deterministic lint, and Agent evidence review. Product execution and blind human review were not run.

## Outcomes

| Category | Release ready | Evidence blocked |
|---|---:|---:|
| machine-learning | 0 | 12 |

| Project | Category | Outcome | Rubric | Lint blockers | Evidence blockers |
|---|---|---|---:|---:|---:|
| PyTorch | machine-learning | evidence_blocked | 6/16 | 0 | 9 |
| TensorFlow | machine-learning | evidence_blocked | 6/16 | 0 | 9 |
| scikit-learn | machine-learning | evidence_blocked | 6/16 | 0 | 9 |
| Keras | machine-learning | evidence_blocked | 6/16 | 0 | 9 |
| Transformers | machine-learning | evidence_blocked | 6/16 | 0 | 9 |
| llama.cpp | machine-learning | evidence_blocked | 6/16 | 0 | 9 |
| Ray | machine-learning | evidence_blocked | 6/16 | 0 | 9 |
| MLflow | machine-learning | evidence_blocked | 6/16 | 0 | 9 |
| BentoML | machine-learning | evidence_blocked | 6/16 | 0 | 9 |
| XGBoost | machine-learning | evidence_blocked | 6/16 | 0 | 9 |
| Apache MXNet | machine-learning | evidence_blocked | 6/16 | 0 | 9 |
| Lightning | machine-learning | evidence_blocked | 6/16 | 0 | 9 |

## Findings

- This breadth round samples training, inference, model serving, and ML lifecycle systems without treating project popularity as evidence completeness.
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
