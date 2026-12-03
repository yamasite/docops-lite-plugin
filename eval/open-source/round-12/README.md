# Open-Source Software Delivery Platforms Benchmark: Round 12

This round applies the source-constrained DocOps Lite task to 12 projects across
CI, CD, Git hosting, build, and deployment systems.

## Projects

Jenkins, Argo CD, Tekton Pipelines, Concourse, Woodpecker CI, Gitea, Flux, GitHub Actions Runner, Earthly, Dagger, Buildkite Agent, Apache Maven.

Every project is fixed to an immutable commit. License files at those commits
were fetched and screened; projects without a standard open-source license or a
stable GitHub evidence source were replaced before inclusion.

## Evidence Rule

Only repository files listed in `manifest.json` may support a guide. Root
overviews plus conventionally named repository-local install, build, or getting
started files were included where found. The `evidence_gate` still requires all
ten slots for `release_ready`; linked external sites are not evidence. Product
execution and blind human review remain `not_run`.

## Run

```bash
python3 eval/open-source/run_benchmark.py \
  --manifest eval/open-source/round-12/manifest.json \
  --output-root eval/open-source/round-12
python3 eval/open-source/summarize_rounds.py
```

The expected source-constrained result is 0 `release_ready` and 12
`evidence_blocked`.
