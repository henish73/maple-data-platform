import json
from pathlib import Path

import pandas as pd

from maple_ingest.sources import boc, statcan, toronto

FIX = Path(__file__).parent / "fixtures"


def test_boc_parse_skips_empty_values():
    df = boc.parse(json.loads((FIX / "boc_valet.json").read_text()))
    assert list(df.columns) == ["obs_date", "series_id", "value"]
    assert len(df) == 3
    assert df["value"].tolist() == [4.75, 4.75, 4.5]


def test_statcan_rent_shape_keeps_focus_cmas_only():
    raw = pd.read_csv(FIX / "statcan_rent_raw.csv", dtype=str)
    df = statcan.shape("statcan_rent", raw)
    assert set(df["geo"]) == {"Toronto, Ontario", "Halifax, Nova Scotia"}
    assert df.loc[df["geo"] == "Toronto, Ontario", "value"].iloc[0] == 1972.0


def test_statcan_suppressed_value_becomes_null():
    raw = pd.read_csv(FIX / "statcan_rent_raw.csv", dtype=str)
    df = statcan.shape("statcan_rent", raw)
    assert df.loc[df["geo"] == "Halifax, Nova Scotia", "value"].isna().all()


def test_toronto_parse_preserves_nulls():
    df = toronto.parse(json.loads((FIX / "toronto_permits.json").read_text()))
    assert df.columns.tolist() == [f.lower() for f in toronto.FIELDS]
    assert df["dwelling_units_created"].isna().sum() == 1
