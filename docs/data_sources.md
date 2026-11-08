# Data sources and licences

Retrieval date for every source: **2026-11-08**. Only small public files are downloaded
(largest: 4 MB zip). Table IDs and endpoints were verified by calling them on that date.

| Source | Dataset / ID | Access | Licence | Notes |
|---|---|---|---|---|
| Bank of Canada | Valet series `V39079` (target overnight rate) | `https://www.bankofcanada.ca/valet/observations/V39079/json` | Bank of Canada terms: https://www.bankofcanada.ca/terms/ | Business-daily; loaded from 2015-01-01. |
| Statistics Canada | 14-10-0380-01 Labour force characteristics, 3-month moving average, by CMA | `https://www150.statcan.gc.ca/n1/tbl/csv/14100380-eng.zip` | Open Government Licence - Canada | Filtered to the six focus CMAs + Canada, `Estimate` rows only. This snapshot ends 2024-12. |
| Statistics Canada (CMHC data) | 34-10-0133-01 CMHC average rents, areas 10,000+ | `.../34100133-eng.zip` | Open Government Licence - Canada (CMHC source, cited) | Annual (October survey). Filtered to the six focus CMAs. |
| Statistics Canada (CMHC data) | 34-10-0135-01 Housing starts, under construction, completions | `.../34100135-eng.zip` | Open Government Licence - Canada (CMHC source, cited) | Monthly, Canada + provinces. |
| Statistics Canada | 14-10-0222-01 SEPH employment and average earnings | `.../14100222-eng.zip` | Open Government Licence - Canada | Monthly, provinces. Income proxy. |
| City of Toronto | Building Permits - Active Permits (`building-permits-active-permits`) | CKAN `datastore_search`, filter `PERMIT_TYPE = New Building` | Open Government Licence - Toronto: https://open.toronto.ca/open-data-licence/ | Snapshot of ACTIVE permits only (2,718 rows incl. revisions). The 67 MB full file is not downloaded. |

## What was verified vs assumed

- Verified live: every URL above returned data; column names and value domains were inspected.
- CMHC publishes through its own Housing Market Information Portal, which was **not** used.
  CMHC series are taken from the StatCan republications (tables 34-10-0133/0135), which avoids
  scraping and keeps one licence. If CMHC-portal data is added later, check CMHC's terms of use first.
- StatCan revises series; a rerun on a new `load_date` adds a new partition and staging keeps
  the latest value per natural key.
- Not used on purpose: LinkedIn / Indeed / Glassdoor (ToS risk).
