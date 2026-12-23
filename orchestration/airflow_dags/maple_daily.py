"""Airflow DAG: ingest -> raw quality gate -> dbt build, the same flow as the Dagster job.

Order: six ingest tasks (one after another), then the quality gate, then `dbt build`.
If the quality gate fails, `dbt_build` is skipped (Airflow's default trigger rule
`all_success`), the same behaviour that `tests/test_quality_gate.py` checks for Dagster.

DuckDB allows one writer at a time, so the ingest tasks run in a chain, not in parallel.

Trigger from the CLI with a mode:
    airflow dags test maple_daily 2026-12-06 --conf '{"mode": "sample"}'
`sample` loads the committed `sample_data/` snapshot (offline). `live` downloads public data.
"""

from __future__ import annotations

import itertools
import os
from datetime import datetime, timedelta
from pathlib import Path

from airflow.decorators import dag, task
from airflow.exceptions import AirflowFailException
from airflow.operators.bash import BashOperator

REPO = Path(os.environ.get("MAPLE_REPO", Path(__file__).resolve().parents[2]))
SOURCES = [
    "boc_policy_rate",
    "statcan_lfs_cma",
    "statcan_rent",
    "statcan_housing_starts",
    "statcan_earnings",
    "toronto_permits",
]


@dag(
    dag_id="maple_daily",
    schedule="0 6 * * *",
    start_date=datetime(2026, 11, 1),
    catchup=False,
    params={"mode": "live"},
    default_args={"retries": 3, "retry_delay": timedelta(seconds=30)},
    tags=["maple", "public-data"],
    doc_md=__doc__,
)
def maple_daily():
    def _ingest(name: str):
        @task(task_id=f"ingest_{name}")
        def run(params=None):
            from maple_ingest import cli, config, loaders

            con = loaders.connect()
            try:
                if (params or {}).get("mode") == "sample":
                    n = loaders.load_parquet_dir(con, name, config.SAMPLE_DIR / f"{name}.parquet")
                else:
                    source_desc, fn = cli.SOURCES[name]
                    n = loaders.load_frame(con, name, fn(), source_desc)
            finally:
                con.close()
            return n

        return run()

    @task(task_id="raw_quality_checks")
    def raw_quality_checks():
        from maple_ingest import loaders, quality

        con = loaders.connect()
        try:
            results = quality.run_checks(con)
        finally:
            con.close()
        failed = [r.name for r in results if not r.passed]
        if failed:
            raise AirflowFailException(f"data quality failed: {failed}")
        return len(results)

    dbt_build = BashOperator(
        task_id="dbt_build",
        bash_command=f"cd {REPO}/dbt && dbt build --profiles-dir .",
    )

    ingest_tasks = [_ingest(n) for n in SOURCES]
    for upstream, downstream in itertools.pairwise(ingest_tasks):
        upstream >> downstream
    ingest_tasks[-1] >> raw_quality_checks() >> dbt_build


maple_daily()
