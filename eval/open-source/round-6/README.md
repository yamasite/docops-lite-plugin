# Open-Source Language Runtime Benchmark: Round 6

This round applies the source-constrained DocOps Lite task to 12 language
runtimes and compiler toolchains.

## Scope

| Area | Projects |
|---|---|
| Systems languages | Rust, Go, Crystal, Swift |
| General-purpose runtimes | CPython, Node.js, Deno, Bun, Ruby, PHP |
| VM-based languages | OpenJDK, Elixir |

Every project is fixed to an immutable commit. The corpus was screened against
the license files at that commit. Zig was replaced by Crystal because the
GitHub Zig repository states that development moved to Codeberg and the mirror
is not current.

## Evidence Rule

Only repository files listed in `manifest.json` may support a guide. This round
enables `evidence_gate`, so all ten required evidence slots must be supported
for `release_ready`.

External installation sites, mutable CI metadata, and dependency files in
other repositories remain outside the evidence boundary. Product execution and
blind human review remain `not_run`.

## Run

```bash
python3 eval/open-source/run_benchmark.py \
  --manifest eval/open-source/round-6/manifest.json \
  --output-root eval/open-source/round-6
python3 eval/open-source/summarize_rounds.py
```

The expected source-constrained result is 7 `release_ready` and 5
`evidence_blocked`.
