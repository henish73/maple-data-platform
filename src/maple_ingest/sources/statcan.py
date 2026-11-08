"""Statistics Canada full-table CSV downloads (Open Government Licence - Canada).

Tables (retrieved 2026-11-08):
  14-10-0380-01 LFS, 3-month moving average, by CMA
  34-10-0133-01 CMHC average rents, areas with 10,000+ population (annual, October survey)
  34-10-0135-01 CMHC housing starts / under construction / completions (monthly)
  14-10-0222-01 SEPH employment and average earnings (monthly, provinces)
"""

from __future__ import annotations

import io
import zipfile

import pandas as pd

from maple_ingest import config
from maple_ingest.sources.http import get

TABLES = {
    "statcan_lfs_cma": "14100380",
    "statcan_rent": "34100133",
    "statcan_housing_starts": "34100135",
    "statcan_earnings": "14100222",
}

COLMAP = {
    "statcan_lfs_cma": {"Labour force characteristics": "characteristic", "Data type": "data_type"},
    "statcan_rent": {"Type of structure": "structure_type", "Type of unit": "unit_type"},
    "statcan_housing_starts": {
        "Housing estimates": "estimate",
        "Type of unit": "unit_type",
        "Seasonal adjustment": "seasonal_adjustment",
    },
    "statcan_earnings": {"Estimate": "estimate"},
}
BASE = {"REF_DATE": "ref_date", "GEO": "geo", "DGUID": "dguid", "VECTOR": "vector", "VALUE": "value"}


def is_focus_cma(geo: str) -> bool:
    return geo.startswith(config.CMA_PREFIXES)


def shape(name: str, raw: pd.DataFrame) -> pd.DataFrame:
    """Rename and subset a raw StatCan CSV frame. Pure function, unit tested."""
    if name == "statcan_lfs_cma":
        raw = raw[raw["Statistics"] == "Estimate"]
        raw = raw[raw["GEO"].map(is_focus_cma) | (raw["GEO"] == "Canada")]
    elif name == "statcan_rent":
        raw = raw[raw["GEO"].map(is_focus_cma)]
    df = raw.rename(columns={**BASE, **COLMAP[name]})
    df = df[[*BASE.values(), *COLMAP[name].values()]].copy()
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    df["ref_date"] = df["ref_date"].astype(str)
    return df.reset_index(drop=True)


def extract(name: str) -> pd.DataFrame:
    pid = TABLES[name]
    r = get(config.STATCAN_CSV.format(pid=pid))
    with zipfile.ZipFile(io.BytesIO(r.content)) as z, z.open(f"{pid}.csv") as f:
        raw = pd.read_csv(f, encoding="utf-8-sig", dtype=str)
    return shape(name, raw)
