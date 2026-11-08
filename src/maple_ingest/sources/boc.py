"""Bank of Canada Valet API: policy interest rate (V39079).

Terms: https://www.bankofcanada.ca/terms/ (retrieved 2026-11-08).
"""

from __future__ import annotations

import pandas as pd

from maple_ingest import config
from maple_ingest.sources.http import get

SERIES = "V39079"  # Target for the overnight rate (business daily)


def parse(payload: dict, series: str = SERIES) -> pd.DataFrame:
    rows = [
        {"obs_date": o["d"], "series_id": series, "value": float(o[series]["v"])}
        for o in payload.get("observations", [])
        if series in o and o[series].get("v") not in (None, "")
    ]
    return pd.DataFrame(rows, columns=["obs_date", "series_id", "value"])


def extract(start_date: str = "2015-01-01") -> pd.DataFrame:
    r = get(config.BOC_VALET.format(series=SERIES), params={"start_date": start_date})
    return parse(r.json())
