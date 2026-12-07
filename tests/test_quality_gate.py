"""The quality check must gate dbt: a failed check stops every dbt asset (MP-007)."""
import sys
from pathlib import Path

import pytest

pytest.importorskip("dagster")
pytest.importorskip("dagster_dbt")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "orchestration"))

import dagster as dg  # noqa: E402
from maple_dagster import definitions as d  # noqa: E402
from maple_ingest import quality  # noqa: E402


def test_every_staging_model_depends_on_quality_check():
    graph = d.defs.resolve_asset_graph()
    staging = [k for k in graph.get_all_asset_keys() if k.path[0] == "staging"]
    assert staging, "no staging assets found"
    for key in staging:
        assert d.QUALITY_GATE_KEY in graph.get(key).parent_keys, key.to_user_string()


def test_failed_check_blocks_dbt(monkeypatch):
    failing = quality.Result("forced failure", 1)
    monkeypatch.setattr(quality, "run_checks", lambda con: [failing])
    result = dg.materialize(
        [d.raw_quality_checks, d.maple_dbt_assets],
        resources=d.defs.resources,
        raise_on_error=False,
    )
    assert not result.success
    materialized = {e.asset_key.to_user_string() for e in result.get_asset_materialization_events()}
    assert not any(k.startswith(("staging", "marts")) for k in materialized)
