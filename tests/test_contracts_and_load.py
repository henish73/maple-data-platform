import json
from pathlib import Path

import pandas as pd
import pandera.errors
import pytest

from maple_ingest import loaders, quality
from maple_ingest.contracts import validate
from maple_ingest.sources import boc, toronto

FIX = Path(__file__).parent / "fixtures"


def boc_df():
    return boc.parse(json.loads((FIX / "boc_valet.json").read_text()))


def test_contract_accepts_valid_boc():
    out = validate("boc_policy_rate", loaders.stamp(boc_df(), "test", "2026-01-01"))
    assert len(out) == 3


def test_contract_rejects_out_of_range_rate():
    df = loaders.stamp(boc_df(), "test", "2026-01-01")
    df.loc[0, "value"] = 99.0
    with pytest.raises(pandera.errors.SchemaErrors):
        validate("boc_policy_rate", df)


def test_contract_rejects_schema_drift_extra_column():
    df = loaders.stamp(boc_df(), "test", "2026-01-01")
    df["surprise"] = 1
    with pytest.raises(pandera.errors.SchemaErrors):
        validate("boc_policy_rate", df)


def test_contract_rejects_bad_date_format():
    df = loaders.stamp(boc_df(), "test", "2026-01-01")
    df.loc[0, "obs_date"] = "06/05/2024"
    with pytest.raises(pandera.errors.SchemaErrors):
        validate("boc_policy_rate", df)


def test_load_is_idempotent_per_load_date(tmp_path):
    con = loaders.connect(tmp_path / "t.duckdb")
    for _ in range(3):
        loaders.load_frame(con, "boc_policy_rate", boc_df(), "test", "2026-01-01", tmp_path)
    assert con.execute("select count(*) from raw.boc_policy_rate").fetchall()[0][0] == 3
    loaders.load_frame(con, "boc_policy_rate", boc_df(), "test", "2026-01-02", tmp_path)
    assert con.execute("select count(*) from raw.boc_policy_rate").fetchall()[0][0] == 6
    assert (tmp_path / "boc_policy_rate" / "load_date=2026-01-01" / "part.parquet").exists()


def test_quality_check_catches_injected_defect(tmp_path):
    con = loaders.connect(tmp_path / "q.duckdb")
    loaders.load_frame(con, "boc_policy_rate", boc_df(), "test", "2026-01-01", tmp_path)
    tor = toronto.parse(json.loads((FIX / "toronto_permits.json").read_text()))
    loaders.load_frame(con, "toronto_permits", tor, "test", "2026-01-01", tmp_path)
    for t, df in {
        "statcan_lfs_cma": pd.DataFrame(
            {"ref_date": ["2024-01"], "geo": ["Canada"], "dguid": ["x"], "vector": ["v1"],
             "value": [5.0], "characteristic": ["Unemployment rate"], "data_type": ["Unadjusted"]}),
        "statcan_rent": pd.DataFrame(
            {"ref_date": ["2024"], "geo": ["Toronto, Ontario"], "dguid": ["x"], "vector": ["v2"],
             "value": [1900.0], "structure_type": ["s"], "unit_type": ["u"]}),
        "statcan_housing_starts": pd.DataFrame(
            {"ref_date": ["2024-01"], "geo": ["Canada"], "dguid": ["x"], "vector": ["v3"],
             "value": [10.0], "estimate": ["Housing starts"], "unit_type": ["Total units"],
             "seasonal_adjustment": ["Unadjusted"]}),
        "statcan_earnings": pd.DataFrame(
            {"ref_date": ["2024-01"], "geo": ["Ontario"], "dguid": ["x"], "vector": ["v4"],
             "value": [1200.0], "estimate": ["Average weekly earnings including overtime for all employees"]}),
    }.items():
        loaders.load_frame(con, t, df, "test", "2026-01-01", tmp_path)
    assert all(r.passed for r in quality.run_checks(con))
    # Inject a defect that bypasses the contract (value is a valid float) but violates a check.
    con.execute("UPDATE raw.statcan_lfs_cma SET value = 140 WHERE characteristic = 'Unemployment rate'")
    failed = [r.name for r in quality.run_checks(con) if not r.passed]
    assert failed == ["lfs: unemployment rate between 0 and 100"]
