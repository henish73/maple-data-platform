"""Schema contracts: each source frame must satisfy these or the load fails loudly."""

from __future__ import annotations

import pandas as pd
import pandera.pandas as pa

_common = {
    "_load_date": pa.Column(str, nullable=False),
    "_source": pa.Column(str, nullable=False),
}

BOC_POLICY_RATE = pa.DataFrameSchema(
    {
        "obs_date": pa.Column(str, pa.Check.str_matches(r"^\d{4}-\d{2}-\d{2}$")),
        "series_id": pa.Column(str),
        "value": pa.Column(float, pa.Check.in_range(0, 30), nullable=False),
        **_common,
    },
    strict=True,
)

_statcan = {
    "ref_date": pa.Column(str, pa.Check.str_matches(r"^\d{4}(-\d{2})?$")),
    "geo": pa.Column(str, nullable=False),
    "dguid": pa.Column(str, nullable=True),
    "vector": pa.Column(str, nullable=False),
    "value": pa.Column(float, nullable=True, coerce=True),
}

STATCAN_LFS = pa.DataFrameSchema(
    {**_statcan, "characteristic": pa.Column(str), "data_type": pa.Column(str), **_common},
    strict=True,
)
STATCAN_RENT = pa.DataFrameSchema(
    {**_statcan, "structure_type": pa.Column(str), "unit_type": pa.Column(str), **_common},
    strict=True,
)
STATCAN_STARTS = pa.DataFrameSchema(
    {
        **_statcan,
        "estimate": pa.Column(str),
        "unit_type": pa.Column(str),
        "seasonal_adjustment": pa.Column(str),
        **_common,
    },
    strict=True,
)
STATCAN_EARNINGS = pa.DataFrameSchema(
    {**_statcan, "estimate": pa.Column(str), **_common}, strict=True
)
TORONTO_PERMITS = pa.DataFrameSchema(
    {
        "permit_num": pa.Column(str, nullable=False),
        "revision_num": pa.Column(str, nullable=True),
        "structure_type": pa.Column(str, nullable=True),
        "ward_grid": pa.Column(str, nullable=True),
        "application_date": pa.Column(str, nullable=True),
        "issued_date": pa.Column(str, nullable=True),
        "status": pa.Column(str, nullable=True),
        "dwelling_units_created": pa.Column(str, nullable=True),
        "est_const_cost": pa.Column(str, nullable=True),
        **_common,
    },
    strict=True,
)

SCHEMAS = {
    "boc_policy_rate": BOC_POLICY_RATE,
    "statcan_lfs_cma": STATCAN_LFS,
    "statcan_rent": STATCAN_RENT,
    "statcan_housing_starts": STATCAN_STARTS,
    "statcan_earnings": STATCAN_EARNINGS,
    "toronto_permits": TORONTO_PERMITS,
}


def validate(name: str, df: pd.DataFrame) -> pd.DataFrame:
    """Raise pandera SchemaErrors listing every violation (lazy)."""
    return SCHEMAS[name].validate(df, lazy=True)
