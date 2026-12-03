# Open-Source Operational Systems Benchmark: Round 4

This round applies the source-constrained DocOps Lite task to 12 projects with
strong environment, permission, state, or cleanup concerns.

## Scope

| Area | Projects |
|---|---|
| Infrastructure as code and configuration | OpenTofu, Pulumi, Ansible |
| Messaging and event streaming | NATS Server, RabbitMQ Server, Apache Kafka |
| Security and identity | Trivy, Falco, Keycloak |
| Embedded and robotics | Zephyr, ESP-IDF, PX4 Autopilot |

All projects are fixed to immutable commits and screened for open-source
licenses. Redpanda was not included because its current source-available
license does not meet this benchmark's strict open-source criterion. The ROS 2
meta-repository was replaced because it does not provide a coherent
single-repository license and runnable source boundary.

## Evidence Rule

Only files listed for a project in `manifest.json` may support its quickstart.
External pages linked from those files remain outside the evidence boundary.
The workflow stops with `evidence_blocked` when credentials, host setup,
hardware selection, commands, success signals, or cleanup behavior are not
supported by the pinned files.

Release-ready build-only guides state that boundary explicitly. They do not
claim runtime product validation.

## Run

```bash
python3 eval/open-source/run_benchmark.py \
  --manifest eval/open-source/round-4/manifest.json
python3 eval/open-source/summarize_rounds.py
```

Product execution and blind human review remain `not_run`.
