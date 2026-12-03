# Open-Source Benchmark Report

Generated: `2026-09-24T07:02:18Z`

## Scope

The full DocOps Lite workflow was applied to 12 pinned repositories. This run evaluated source control, state transitions, document generation, deterministic lint, and Agent evidence review. Product execution and blind human review were not run.

## Outcomes

| Category | Release ready | Evidence blocked |
|---|---:|---:|
| infrastructure-as-code | 0 | 2 |
| configuration-management | 0 | 1 |
| messaging | 0 | 2 |
| event-streaming | 1 | 0 |
| security-scanner | 1 | 0 |
| runtime-security | 1 | 0 |
| identity | 0 | 1 |
| embedded-runtime | 0 | 2 |
| robotics-simulation | 1 | 0 |

| Project | Category | Outcome | Rubric | Release blockers |
|---|---|---|---:|---:|
| OpenTofu | infrastructure-as-code | evidence_blocked | 6/16 | 0 |
| Pulumi | infrastructure-as-code | evidence_blocked | 6/16 | 0 |
| Ansible | configuration-management | evidence_blocked | 6/16 | 0 |
| NATS Server | messaging | evidence_blocked | 6/16 | 0 |
| RabbitMQ Server | messaging | evidence_blocked | 6/16 | 0 |
| Apache Kafka | event-streaming | release_ready | 14/16 | 0 |
| Trivy | security-scanner | release_ready | 14/16 | 0 |
| Falco | runtime-security | release_ready | 14/16 | 0 |
| Keycloak | identity | evidence_blocked | 6/16 | 0 |
| Zephyr | embedded-runtime | evidence_blocked | 6/16 | 0 |
| ESP-IDF | embedded-runtime | evidence_blocked | 6/16 | 0 |
| PX4 Autopilot | robotics-simulation | release_ready | 14/16 | 0 |

## Findings

- Infrastructure-as-code introductions can show a complete deployment sequence while omitting credentials, state-backend selection, and concrete prompt inputs.
- Repository-local demo configurations can close an operational evidence gap while also exposing critical privilege, host-mount, port, and cleanup boundaries.
- Build-only first-success tasks remain useful for complex products when the pinned source states exact prerequisites, commands, and output locations.
- Embedded projects often document application commands but delegate host toolchain installation and target selection to external guides.
- Strict open-source selection must reject source-available licenses and repositories that do not provide a coherent project-level license boundary.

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
