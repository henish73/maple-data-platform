# Why Maple has two orchestrators

The same flow exists twice on purpose: ingest six sources, run the raw quality gate, run `dbt build`.

| | Dagster | Airflow |
|---|---|---|
| File | `orchestration/maple_dagster/definitions.py` | `orchestration/airflow_dags/maple_daily.py` |
| Model | Assets: each table and dbt model is a node | Tasks: each step is a node |
| dbt | One node per dbt model, read from the manifest | One `dbt build` task |
| Gate | Every staging model depends on `raw_quality_checks`; tested in `tests/test_quality_gate.py` | `dbt_build` runs only if `raw_quality_checks` succeeds (default trigger rule) |
| Schedule | Daily 06:00 America/Toronto | Same cron, same time zone intent |
| Local run | Python on any OS | Docker (Airflow does not run on Windows) |

Why both: Dagster is the main orchestrator for this project. The Airflow DAG shows the same pipeline in the tool that many job postings name, and it makes the difference visible: asset graph versus task graph. Only one of them should run on a schedule in a real deployment.

Limits:
- DuckDB allows one writer, so the Airflow ingest tasks run one after another, not in parallel.
- The Airflow DAG has a `mode` parameter: `sample` loads the committed `sample_data/` snapshot, `live` downloads public data.
- The Airflow gate was checked on a passing run only. A forced failure was tested for Dagster, not for Airflow.

Run the Airflow DAG once, offline, in Docker from the repo root:

```powershell
docker run --rm -v "${PWD}:/opt/maple" -e MAPLE_REPO=/opt/maple -e AIRFLOW__CORE__LOAD_EXAMPLES=False -e AIRFLOW__CORE__DAGS_FOLDER=/opt/maple/orchestration/airflow_dags apache/airflow:2.10.5-python3.11 bash -c "pip install -q -e /opt/maple 'dbt-duckdb>=1.9'; airflow db migrate; airflow dags test maple_daily 2026-12-06 --conf '{\"mode\": \"sample\"}'"
```
