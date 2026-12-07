"""Dagster definitions: raw ingestion assets -> quality check -> dbt assets, daily schedule."""


import logging
from datetime import datetime
from pathlib import Path

import dagster as dg
from dagster_dbt import DagsterDbtTranslator, DbtCliResource, DbtProject, dbt_assets

from maple_ingest import cli, loaders, quality

ROOT = Path(__file__).resolve().parents[2]
ALERT_LOG = ROOT / "logs" / "alerts.log"
retry = dg.RetryPolicy(max_retries=3, delay=30)

dbt_project = DbtProject(project_dir=ROOT / "dbt", profiles_dir=ROOT / "dbt")
dbt_project.prepare_if_dev()


def _make_raw_asset(name: str):
    source_desc, fn = cli.SOURCES[name]

    @dg.asset(name=name, key_prefix=["raw"], group_name="ingestion", retry_policy=retry,
              description=f"Download {source_desc} and load raw.{name} (idempotent per load_date).")
    def _asset(context: dg.AssetExecutionContext) -> dg.MaterializeResult:
        con = loaders.connect()
        n = loaders.load_frame(con, name, fn(), source_desc)
        con.close()
        context.log.info("loaded %s rows", n)
        return dg.MaterializeResult(metadata={"rows": n})

    return _asset


raw_assets = [_make_raw_asset(n) for n in cli.SOURCES]


@dg.asset(deps=[a for a in raw_assets], group_name="quality", retry_policy=retry,
          description="Raw-layer expectations; fails the run if any check fails.")
def raw_quality_checks() -> dg.MaterializeResult:
    con = loaders.connect()
    results = quality.run_checks(con)
    con.close()
    failed = [r.name for r in results if not r.passed]
    if failed:
        raise dg.Failure(f"data quality failed: {failed}")
    return dg.MaterializeResult(metadata={"checks_passed": len(results)})


QUALITY_GATE_KEY = dg.AssetKey("raw_quality_checks")


class GatedDbtTranslator(DagsterDbtTranslator):
    """Make every dbt node that reads a raw source also depend on raw_quality_checks.

    Without this, staging models depend on the raw tables directly and dbt would run
    even when the quality check fails. With it, a failed check blocks all of dbt.
    """

    def get_asset_spec(self, manifest, unique_id, project):
        spec = super().get_asset_spec(manifest, unique_id, project)
        if any(dep.asset_key.path[:1] == ["raw"] for dep in spec.deps):
            spec = spec.merge_attributes(deps=[QUALITY_GATE_KEY])
        return spec


@dbt_assets(manifest=dbt_project.manifest_path, dagster_dbt_translator=GatedDbtTranslator())
def maple_dbt_assets(context: dg.AssetExecutionContext, dbt: DbtCliResource):
    yield from dbt.cli(["build"], context=context).stream()


@dg.run_failure_sensor(name="log_failure_alert")
def log_failure_alert(context: dg.RunFailureSensorContext):
    ALERT_LOG.parent.mkdir(exist_ok=True)
    line = f"{datetime.now().isoformat()} FAILED run={context.dagster_run.run_id} job={context.dagster_run.job_name}: {context.failure_event.message}\n"
    with ALERT_LOG.open("a", encoding="utf-8") as f:
        f.write(line)
    logging.getLogger("maple.alert").error(line.strip())


daily_job = dg.define_asset_job("daily_refresh", selection=dg.AssetSelection.all())
daily_schedule = dg.ScheduleDefinition(job=daily_job, cron_schedule="0 6 * * *",
                                       execution_timezone="America/Toronto")

defs = dg.Definitions(
    assets=[*raw_assets, raw_quality_checks, maple_dbt_assets],
    schedules=[daily_schedule],
    sensors=[log_failure_alert],
    resources={"dbt": DbtCliResource(project_dir=dbt_project)},
)

