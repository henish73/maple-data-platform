# Runbook

| Task | Command |
|---|---|
| Fresh full run (network) | `make ingest quality dbt-build` |
| Offline run from committed sample | `make sample quality dbt-build` |
| Orchestrated run, in-process | `make pipeline` |
| Dagster UI + schedule (daily 06:00 America/Toronto) | `make dagster`, then http://localhost:3000 |
| Refresh one source after a StatCan revision | `python -m maple_ingest.cli ingest --only statcan_rent`, then `make dbt-build` |
| Backfill / reload a day | Loads are partition-replace per `load_date`; rerun the asset in Dagster or `ingest --only X`. Past dates cannot be re-fetched (sources only serve current data) |
| Alerts | Run failures append to `logs/alerts.log` (Dagster `run_failure_sensor`) |
| Refresh the committed sample | `python -m maple_ingest.cli export-sample` |
| Results tables for README | `python -X utf8 scripts/results.py > docs/results.md` |
