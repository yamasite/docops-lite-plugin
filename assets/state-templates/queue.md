---
schema: docops/queue/v1
updated_at: YYYY-MM-DDTHH:MM:SSZ
last_run_id: unknown
---

# Work Queue

| Task ID | Task | Status | Document IDs | Source IDs | Acceptance | Owner | Next Step |
|---|---|---|---|---|---|---|---|

Allowed status values: `pending`, `planned`, `in_progress`, `blocked`, `completed`.

## Transition Log

| At | Task ID | From | To | Reason | Run ID |
|---|---|---|---|---|---|

## Decision Queue

| Decision ID | Status | Question | Evidence | Recommendation | Options and Impact | Default Action | Owner |
|---|---|---|---|---|---|---|---|

Allowed decision status values: `pending`, `approved`, `revise`, `deferred`,
`rejected`, `superseded`.

## Decision Log

| At | Decision ID | Decision | Reason | Affected Task IDs | Decided By | Run ID |
|---|---|---|---|---|---|---|
