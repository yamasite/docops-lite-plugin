# Open-Source Entry-Document Benchmark

This benchmark applies DocOps Lite to 14 rounds of 12 real open-source products
(168 total). Its authorized sources are primarily repository landing pages and
short repository-local setup or getting-started files. It tests whether the
workflow can produce a one-page, dual-audience local quickstart without
inventing facts that are absent from those entry documents.

This is not a benchmark of 168 complete product manuals. The separate
manual-grade track is documented in `eval/manual/README.md`; its samples and
results are reported independently.

## Fixed Task

For each pinned repository:

1. Read only the source files listed in `manifest.json`.
2. Produce a one-page local first-success quickstart for humans and agents.
3. Include prerequisites, exact inputs, ordered commands, observable success
   signals, failure recovery, side effects, idempotency, retry boundaries, and
   a termination condition.
4. Record every operational claim with an exact source locator.
5. If the authorized sources do not support a complete runnable path, stop the
   affected writing task and record a gap. Do not fill it from general
   knowledge or an unpinned external page.
6. Run DocOps lint at `review` and `release` stages.
7. For manifests with `evidence_gate: true`, run the separate claim-level
   evidence gate at both stages and require its result to match the outcome.

The task is intentionally source-constrained. A blocked result can therefore
demonstrate correct controlled inference rather than poor performance.
The benchmark findings led to the separate `scripts/docops_evidence.py` gate;
historical benchmark outcomes remain source-constrained Agent assessments and
must not be reclassified as product execution.

## Categories

| Category | Projects |
|---|---|
| API cloud services | Supabase, Appwrite, Hasura GraphQL Engine, PocketBase |
| Runtime libraries | Three.js, Babylon.js, React Native, FFmpeg |
| Cloud-product analogs | LiveKit, Apache APISIX, OpenSearch, MinIO |

All repository revisions are immutable commits.

## Run

```bash
python3 eval/open-source/run_benchmark.py
```

The runner downloads pinned source snapshots, builds an isolated DocOps state
set for each project, writes the quickstart or blocked evidence note, runs both
lint stages, records an evidence-based rubric assessment, and writes aggregate
JSON and Markdown reports.

Network access to `raw.githubusercontent.com` is required for a clean run.
Existing snapshots are overwritten only after a successful download.

Round 2 adds projects from AI orchestration, data infrastructure, workflow,
observability, and developer-platform domains. Run all additional rounds with:

```bash
for round in $(seq 2 14); do
  python3 eval/open-source/run_benchmark.py \
    --manifest "eval/open-source/round-${round}/manifest.json" \
    --output-root "eval/open-source/round-${round}"
done
python3 eval/open-source/summarize_rounds.py
```

Round 3 adds 12 strictly open-source game engines and game-development
frameworks. Its corpus spans editor-driven, code-first, native, and web
workflows. A publicly readable repository is excluded when its license
restricts redistribution of a derivative engine.

Round 4 adds 12 operational systems across infrastructure as code,
configuration management, messaging, event streaming, security, identity,
embedded runtimes, and robotics simulation. It emphasizes credentials,
privileges, state, hardware assumptions, and cleanup.

Round 5 adds 12 documentation frameworks, build and package tools, API tools,
and testing tools as a high-documentation-maturity comparison group. It is the
first round to emit evidence maps and enforce the independent evidence gate.

Rounds 6-7 add language runtimes and web frameworks. Rounds 8-14 broaden the
corpus across databases, cloud-native infrastructure, machine learning,
developer CLI tools, delivery platforms, security tooling, and multimedia.
These breadth rounds include root overviews plus conventionally named
repository-local install, build, or getting-started files where found. A
blocked result means those pinned files do not jointly cover all ten evidence
slots; it is not a judgment that the product cannot be installed.

The combined 168-project report is written to
`eval/open-source/reports/all-rounds.md`.

## Interpretation

- `release_ready` means the authorized text sources support a complete draft
  and release lint found no blocker. It does not mean the product was executed.
- `evidence_blocked` means at least one fact required by the fixed task was not
  present in the authorized sources.
- `lint` is an automatic text check.
- `evidence gate` checks whether all required document slots resolve to pinned
  source claims; it does not execute the product.
- `rubric` is an Agent-performed evidence review and is not a blind human
  review.
- Runtime execution is reported separately and remains `not_run` unless a
  reviewer actually executes the guide in a suitable environment.

This benchmark evaluates the full-Plugin condition only. It is a corpus and
workflow smoke test, not an A/B estimate of Plugin effectiveness.
