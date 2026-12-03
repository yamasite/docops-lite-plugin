# Open-Source Manual Benchmark

This track evaluates DocOps Lite against manual-grade documentation rather
than repository landing pages.

## Inclusion Contract

A sample qualifies only when all of the following are true:

1. The documentation is maintained in an official upstream repository.
2. The repository and selected documentation have a standard open-source or
   open-content license at the pinned commit.
3. The evidence set contains at least three connected manual chapters.
4. At least two selected chapters are procedural, such as installation,
   quickstart, tutorial, operation, troubleshooting, or cleanup.
5. Non-license manual content is at least 12 KiB.
6. README files provide at most navigation or project identity and cannot be
   the sole source for any operational evidence slot.
7. Every supported claim resolves to an exact line in a pinned source file.

Samples that fail this contract are rejected before the benchmark. A qualifying
manual may still produce `evidence_blocked` when its selected chapters do not
support all ten claim-level evidence slots required by the fixed task.

## Fixed Task

For each manual, produce a one-page local first-success quickstart for humans
and agents. The output must cover prerequisites, inputs, ordered steps,
observable success, failure recovery, side effects, idempotency, retry limits,
and termination without using facts outside the pinned manual chapters.

Product execution and blind human review remain separate stages and are
reported as `not_run` unless they are actually performed.

## Run

```bash
python3 eval/manual/build_manifest.py
python3 eval/open-source/run_benchmark.py \
  --manifest eval/manual/round-1/manifest.json \
  --output-root eval/manual/round-1
python3 eval/manual/validate_corpus.py
python3 eval/manual/summarize.py
```

The manual-track report is written to
`eval/manual/reports/manual-round-1.md`. Do not combine its counts with the
entry-document benchmark under `eval/open-source/`.

The experiment validity assessment and Chinese summary are in
`eval/manual/MANUAL_EXPERIMENT_SUMMARY.md`.
