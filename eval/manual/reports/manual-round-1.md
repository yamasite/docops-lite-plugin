# Manual-Grade Benchmark: Round 1

Generated: `2026-09-24T09:39:49Z`

## Scope

This is a separate manual-grade track. It uses connected chapters from official, pinned documentation repositories; README files supply zero operational claims. It must not be combined with the 168-project entry-document benchmark.

- Manuals: 12
- Manual chapters: 50
- Non-license manual content: 754130 bytes
- Resolved claim-level citations: 83
- Product execution: not run
- Blind human review: not run

## Results

| Manual | Chapters | Procedural | Claims | Slots | Outcome |
|---|---:|---:|---:|---:|---|
| The Rust Programming Language | 4 | 3 | 7 | 7/10 | evidence_blocked |
| Django Documentation | 4 | 3 | 6 | 7/10 | evidence_blocked |
| Flask Documentation | 4 | 3 | 7 | 9/10 | evidence_blocked |
| FastAPI Documentation | 4 | 4 | 6 | 7/10 | evidence_blocked |
| Vue Documentation | 4 | 3 | 6 | 6/10 | evidence_blocked |
| Vite Documentation | 4 | 4 | 6 | 7/10 | evidence_blocked |
| Kubernetes Documentation | 5 | 5 | 8 | 9/10 | evidence_blocked |
| Helm Documentation | 4 | 4 | 7 | 9/10 | evidence_blocked |
| Prometheus Documentation | 4 | 3 | 6 | 5/10 | evidence_blocked |
| Godot Documentation | 5 | 4 | 7 | 7/10 | evidence_blocked |
| PostgreSQL Manual | 4 | 4 | 9 | 9/10 | evidence_blocked |
| Transformers Documentation | 4 | 4 | 8 | 9/10 | evidence_blocked |

All 12 documents passed release lint with zero blockers. All 12 were blocked by the independent evidence gate because at least one required slot lacked an explicit statement in the selected manual chapters.

## Missing Evidence

| Slot | Manuals missing it |
|---|---:|
| retry | 10 |
| idempotency | 8 |
| termination | 7 |
| recovery | 3 |
| side_effects | 1 |

## Interpretation

- Manual-grade documentation substantially improves procedural coverage: five manuals cover 9/10 required slots.
- Retry is the dominant residual gap. Conventional manuals often document commands and troubleshooting without defining an Agent retry budget.
- A 0/12 release-ready result under this contract does not mean the manuals are poor. It shows that the ten-slot release contract is stricter than conventional human-oriented manuals.
- No product was executed, so these results measure evidence coverage and controlled inference only.
