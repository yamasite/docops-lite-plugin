# Open-Source Product Benchmark: Round 2

This round extends the source-constrained benchmark to 12 additional projects
across AI orchestration, data infrastructure, workflow systems, observability,
and developer platforms.

## Corpus

| Domain | Projects |
|---|---|
| Agent frameworks | LangChain, LangGraph, Deep Agents, LlamaIndex, Haystack |
| Data platforms | Qdrant, ClickHouse |
| Workflow orchestration | Temporal, Apache Airflow |
| Observability | Grafana, OpenTelemetry Collector |
| Developer platforms | Backstage |

LangServe was considered but excluded because its current license restricts
hosted or managed service use and therefore does not meet this benchmark's
strict open-source selection rule.

## Run

From the repository root:

```bash
python3 eval/open-source/run_benchmark.py \
  --manifest eval/open-source/round-2/manifest.json
```

The shared runner uses the manifest directory as the output root. It downloads
only the pinned files listed in the manifest and writes isolated `sources/`,
`runs/`, and `reports/` directories for this round.

The fixed task, interpretation rules, and limitations are the same as round 1:
product execution and blind human review are not performed by the automated
runner.
