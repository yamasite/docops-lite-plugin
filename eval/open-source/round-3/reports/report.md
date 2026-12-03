# Open-Source Benchmark Report

Generated: `2026-09-24T06:29:42Z`

## Scope

The full DocOps Lite workflow was applied to 12 pinned repositories. This run evaluated source control, state transitions, document generation, deterministic lint, and Agent evidence review. Product execution and blind human review were not run.

## Outcomes

| Category | Release ready | Evidence blocked |
|---|---:|---:|
| general-purpose-engine | 2 | 1 |
| ecs-engine | 0 | 1 |
| editor-runtime-engine | 1 | 0 |
| no-code-engine | 0 | 1 |
| python-engine | 0 | 1 |
| dotnet-framework | 0 | 1 |
| jvm-framework | 0 | 1 |
| web-engine | 0 | 2 |
| lua-framework | 0 | 1 |

| Project | Category | Outcome | Rubric | Release blockers |
|---|---|---|---:|---:|
| Godot Engine | general-purpose-engine | evidence_blocked | 6/16 | 0 |
| Bevy | ecs-engine | evidence_blocked | 6/16 | 0 |
| Open 3D Engine | general-purpose-engine | release_ready | 14/16 | 0 |
| Stride | general-purpose-engine | release_ready | 14/16 | 0 |
| Cocos Engine | editor-runtime-engine | release_ready | 14/16 | 0 |
| GDevelop | no-code-engine | evidence_blocked | 6/16 | 0 |
| Panda3D | python-engine | evidence_blocked | 6/16 | 0 |
| MonoGame | dotnet-framework | evidence_blocked | 6/16 | 0 |
| libGDX | jvm-framework | evidence_blocked | 6/16 | 0 |
| Phaser | web-engine | evidence_blocked | 6/16 | 0 |
| PlayCanvas Engine | web-engine | evidence_blocked | 6/16 | 0 |
| LOVE | lua-framework | evidence_blocked | 6/16 | 0 |

## Findings

- Game-engine repositories frequently delegate first-project instructions to separately maintained websites, wikis, editors, or setup tools.
- Engine source-build instructions can support a bounded first-success even when game-authoring instructions are absent, provided prerequisites, commands, and observable build outputs are explicit.
- A repository being publicly readable or describing itself as open source is not sufficient for strict inclusion; Defold was excluded because its license restricts commercialization of derivative game-engine products.
- Editor-driven workflows are difficult to reconstruct safely from a root README when exact UI steps and success signals are not pinned in the repository.
- Mutable package selectors and generated templates remain reproducibility limits even when the repository evidence supports a runnable path.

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
