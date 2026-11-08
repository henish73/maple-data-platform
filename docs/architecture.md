# Architecture

See the Mermaid diagram in the README. Layers:

1. **Extract**: `src/maple_ingest/sources/*` (httpx with retry/backoff).
2. **Contract + load**: pandera validation, Parquet written to `data/raw/<table>/load_date=<d>/part.parquet`,
   then a delete-and-insert of that `_load_date` partition in DuckDB `raw.*` inside one transaction.
   Re-running the same day replaces the partition (idempotent); a new day appends a partition.
3. **Transform**: dbt (DuckDB adapter). `staging` (views: rename, cast, dedupe to latest load, no joins)
   then `marts` (star schema tables + two analytical marts).
4. **Orchestrate**: Dagster assets: 6 raw assets and a quality asset; dbt models are loaded from the manifest
   (the dbt `source()` keys line up with the raw asset keys, so lineage is raw -> staging -> marts).
5. **Serve**: Streamlit dashboard reading the marts read-only.

## ER diagram

```mermaid
erDiagram
  dim_geography ||--o{ fct_rent_annual : geography_key
  dim_geography ||--o{ fct_labour_monthly : geography_key
  dim_geography ||--o{ fct_earnings_monthly : geography_key
  dim_geography ||--o{ fct_housing_starts_monthly : geography_key
  dim_date ||--o{ fct_policy_rate_daily : date_day
  dim_geography { string geography_key PK string geo_name string geo_level string cma_name string province_name }
  dim_date { date date_day PK int date_key int year int quarter int month }
  fct_rent_annual { string geography_key FK int year string unit_type double avg_monthly_rent_cad }
  fct_labour_monthly { string geography_key FK date month_start double unemployment_rate_pct }
  fct_earnings_monthly { string geography_key FK date month_start double avg_weekly_earnings_cad }
  fct_housing_starts_monthly { string geography_key FK date month_start double housing_starts }
  fct_policy_rate_daily { date date_day FK double policy_rate_pct }
  fct_building_permits { string permit_num PK date issued_date int dwelling_units_created }
```

`fct_building_permits` is Toronto-only and has no geography key (ward grid only).
`mart_affordability` and `mart_toronto_activity` are built from these facts.

## Environments
- `dev` (default): DuckDB file, used locally and in CI.
- `pg`: dbt-postgres target defined in `dbt/profiles.yml` (`docker-compose.yml` provides Postgres 16). **Not exercised in verified runs.**
- `prod`: BigQuery target is config only (no credentials, not run). Needs an owner account.
