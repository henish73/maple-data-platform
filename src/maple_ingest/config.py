from __future__ import annotations

import os
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DB_PATH = Path(os.environ.get("MAPLE_DB_PATH", ROOT / "data" / "warehouse" / "maple.duckdb"))
RAW_DIR = Path(os.environ.get("MAPLE_RAW_DIR", ROOT / "data" / "raw"))
SAMPLE_DIR = ROOT / "sample_data"

# Focus Census Metropolitan Areas (the question in the README). StatCan GEO strings carry the
# province suffix ("Toronto, Ontario"), so we match on the leading name.
CMA_PREFIXES = ("Toronto", "Ottawa-Gatineau", "Montréal", "Vancouver", "Calgary", "Halifax")

STATCAN_CSV = "https://www150.statcan.gc.ca/n1/tbl/csv/{pid}-eng.zip"
BOC_VALET = "https://www.bankofcanada.ca/valet/observations/{series}/json"
TORONTO_CKAN = "https://ckan0.cf.opendata.inter.prod-toronto.ca/api/3/action/datastore_search"
TORONTO_PERMITS_RESOURCE = "6d0229af-bc54-46de-9c2b-26759b01dd05"


def today() -> str:
    return date.today().isoformat()
