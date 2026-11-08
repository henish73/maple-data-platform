"""City of Toronto Open Data (CKAN): Building Permits - Active Permits.

Licence: Open Government Licence - Toronto (https://open.toronto.ca/open-data-licence/),
retrieved 2026-11-08. Only PERMIT_TYPE = 'New Building' rows and the modelled columns are
requested through the datastore API (a small slice of a 67 MB file).
"""

from __future__ import annotations

import json

import pandas as pd

from maple_ingest import config
from maple_ingest.sources.http import get

FIELDS = [
    "PERMIT_NUM", "REVISION_NUM", "STRUCTURE_TYPE", "WARD_GRID", "APPLICATION_DATE",
    "ISSUED_DATE", "STATUS", "DWELLING_UNITS_CREATED", "EST_CONST_COST",
]


def parse(records: list[dict]) -> pd.DataFrame:
    df = pd.DataFrame(records, columns=FIELDS)
    df.columns = [c.lower() for c in df.columns]
    return df.astype(object).where(df.notna(), None)


def extract(page: int = 5000) -> pd.DataFrame:
    out: list[dict] = []
    offset = 0
    while True:
        params = {
            "resource_id": config.TORONTO_PERMITS_RESOURCE,
            "filters": json.dumps({"PERMIT_TYPE": "New Building"}),
            "fields": ",".join(FIELDS),
            "limit": page,
            "offset": offset,
        }
        res = get(config.TORONTO_CKAN, params=params).json()["result"]
        out += res["records"]
        offset += page
        if offset >= res["total"]:
            break
    return parse(out)
