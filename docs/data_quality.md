# Data quality strategy

| Layer | Mechanism | Where | On failure |
|---|---|---|---|
| Ingest | pandera contracts (`strict=True`, ranges, regex dates, nullability) | `src/maple_ingest/contracts.py` | Load aborts before any write; all violations listed (lazy validation) |
| Raw | 13 SQL expectations (range, uniqueness, format, non-empty, future dates) | `src/maple_ingest/quality.py`, `maple quality` | Non-zero exit; the Dagster `raw_quality_checks` asset fails the run |
| Staging / marts | 52 dbt data tests: unique, not_null, accepted_values, relationships, unique combination of columns, 4 singular tests | `dbt/models/**/_*.yml`, `dbt/tests/` | `dbt build` fails; downstream models skipped |
| Freshness | `dbt source freshness` on `_load_date` (warn 8 d, error 40 d) | `_sources.yml` | Report only |

## Deliberately broken input is caught

`tests/test_contracts_and_load.py` injects defects and asserts they are caught:
a rate of 99% and an extra column are rejected by the contract; a row updated to an unemployment
rate of 140 (a valid float, so it passes the contract) is caught by exactly one raw expectation
(`lfs: unemployment rate between 0 and 100`).
