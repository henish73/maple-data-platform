# ADR 0001: Grain of each fact

Status: accepted (owner review of the affordability definition still pending).

| Fact | Grain | Why |
|---|---|---|
| `fct_rent_annual` | CMA x year x unit type | The CMHC rent survey is annual (October). Monthly rent would be invented. |
| `fct_labour_monthly` | geography x month | LFS CMA data is a 3-month moving average, monthly. |
| `fct_earnings_monthly` | province x month | SEPH earnings exist for provinces, not CMAs. |
| `fct_housing_starts_monthly` | province x month | Table 34-10-0135 has no CMA breakdown. |
| `fct_building_permits` | permit (original revision) | Revision rows repeat the permit with cost 0; keeping them would double count permits and dwelling units. |
| `fct_policy_rate_daily` | business day | Native grain. |

## Consequence: `mart_affordability` is annual
The planning doc proposed CMA-month. Because rents are annual, the honest grain is CMA-year.
Joining annual rent to monthly labour data on a month key would repeat the rent 12 times, and a
SUM or AVG over it would double count. Labour and earnings are aggregated to the year first (and only
complete 12-month years are used for income).

## Wrong join example
`fct_rent_annual JOIN fct_labour_monthly ON geography_key` fans out 12x per CMA-year. Aggregating
first (the `unemployment` CTE in the mart) prevents it.

## Other decisions
- Surrogate key = md5 of the natural key via a local macro (no `dbt_utils` dependency, so `dbt build` needs no network).
- Staging dedupes to the latest `_load_date` per natural key, so StatCan revisions overwrite older values while raw keeps history.
- DuckDB is the default engine. Adapter differences for Postgres/BigQuery (`QUALIFY`, `strptime`, `generate_series`) would need porting; not done.
