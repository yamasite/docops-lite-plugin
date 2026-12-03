# Open-Source Entry-Document Benchmark: All Rounds

Generated: `2026-09-24T09:36:00Z`

## Coverage

| Round | Projects | Release ready | Evidence blocked |
|---|---:|---:|---:|
| round-1 | 12 | 7 | 5 |
| round-2 | 12 | 4 | 8 |
| round-3 | 12 | 3 | 9 |
| round-4 | 12 | 4 | 8 |
| round-5 | 12 | 10 | 2 |
| round-6 | 12 | 7 | 5 |
| round-7 | 12 | 1 | 11 |
| round-8 | 12 | 0 | 12 |
| round-9 | 12 | 0 | 12 |
| round-10 | 12 | 0 | 12 |
| round-11 | 12 | 0 | 12 |
| round-12 | 12 | 0 | 12 |
| round-13 | 12 | 0 | 12 |
| round-14 | 12 | 0 | 12 |
| Total | 168 | 36 | 132 |

## Category Results

| Category | Projects | Release ready | Evidence blocked |
|---|---:|---:|---:|
| api-cloud-service | 4 | 2 | 2 |
| runtime-library | 4 | 1 | 3 |
| cloud-product-analog | 4 | 4 | 0 |
| agent-framework | 5 | 0 | 5 |
| data-platform | 2 | 1 | 1 |
| workflow-orchestration | 2 | 1 | 1 |
| observability | 2 | 1 | 1 |
| developer-platform | 1 | 1 | 0 |
| general-purpose-engine | 3 | 2 | 1 |
| ecs-engine | 1 | 0 | 1 |
| editor-runtime-engine | 1 | 1 | 0 |
| no-code-engine | 1 | 0 | 1 |
| python-engine | 1 | 0 | 1 |
| dotnet-framework | 1 | 0 | 1 |
| jvm-framework | 1 | 0 | 1 |
| web-engine | 2 | 0 | 2 |
| lua-framework | 1 | 0 | 1 |
| infrastructure-as-code | 2 | 0 | 2 |
| configuration-management | 1 | 0 | 1 |
| messaging | 2 | 0 | 2 |
| event-streaming | 1 | 1 | 0 |
| security-scanner | 1 | 1 | 0 |
| runtime-security | 1 | 1 | 0 |
| identity | 1 | 0 | 1 |
| embedded-runtime | 2 | 0 | 2 |
| robotics-simulation | 1 | 1 | 0 |
| documentation-framework | 3 | 3 | 0 |
| build-tool | 2 | 2 | 0 |
| package-manager | 1 | 1 | 0 |
| api-tool | 3 | 2 | 1 |
| testing-tool | 3 | 2 | 1 |
| language-runtime | 12 | 7 | 5 |
| web-framework | 12 | 1 | 11 |
| database | 12 | 0 | 12 |
| cloud-native | 12 | 0 | 12 |
| machine-learning | 12 | 0 | 12 |
| developer-cli | 12 | 0 | 12 |
| delivery-platform | 12 | 0 | 12 |
| security-tooling | 12 | 0 | 12 |
| multimedia | 12 | 0 | 12 |

## Cross-Round Findings

- These 168 samples are entry-document cases, primarily README and short repository-local setup pages; they are not 168 manuals.
- Repository-level documentation quality varies more by task than by project popularity.
- AI framework introductions frequently omit provider setup, credentials, concrete inputs, or expected output needed for autonomous execution.
- Game-engine repositories frequently delegate first-project setup to external sites, wikis, or editor workflows that are outside the pinned repository evidence boundary.
- Public source availability is not an open-source license guarantee; license restrictions must be checked before corpus inclusion.
- Operational projects expose evidence requirements beyond commands: credentials, host privileges, persistent state, ports, and cleanup must all be supported before a runnable guide is safe.
- Repository-local tutorials produce substantially stronger coverage than root README files, but mature projects can still omit a repository-local installation path or concrete execution target.
- Breadth rounds across databases, cloud-native infrastructure, machine learning, developer tools, delivery platforms, security, and multimedia found that setup commands alone rarely document recovery, idempotency, retry limits, and termination together.
- Pinning a commit preserves evidence but does not resolve conflicts between files at that commit.
- Text lint remained clean for evidence-blocked notes, reinforcing the need for a separate evidence-coverage gate.

Product execution and blind human review remain pending and must be reported separately from these source-constrained results.
