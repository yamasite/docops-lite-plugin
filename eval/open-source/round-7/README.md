# Open-Source Web Framework Benchmark: Round 7

This round tests 12 web UI frameworks and application frameworks against the
source-constrained local first-success task.

## Scope

React, Vue, Angular, Svelte, Next.js, Nuxt, Astro, Vite, React Router, Qwik,
Solid, and HTMX are each fixed to an immutable commit and screened against the
license file at that commit.

## Evidence Rule

Only files listed in `manifest.json` may support a guide. External framework
documentation and mutable package scaffolds are not treated as evidence for
missing prerequisites, prompts, success signals, or recovery behavior.

## Run

```bash
python3 eval/open-source/run_benchmark.py \
  --manifest eval/open-source/round-7/manifest.json \
  --output-root eval/open-source/round-7
```

The expected result is 1 `release_ready` and 11 `evidence_blocked`. Product
execution and blind human review remain `not_run`.
