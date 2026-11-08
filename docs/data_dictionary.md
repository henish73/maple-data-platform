# Data dictionary and metric definitions

## Dimensions
| Table | Grain | Key | Notes |
|---|---|---|---|
| `dim_date` | day, 2005-2027 | `date_key` (yyyymmdd) | Generated in SQL. |
| `dim_geography` | geography | `geography_key` = md5(`geo_name`) | Six CMAs, five provinces, Canada. Built from seed `cma_crosswalk`. |

## Facts
| Table | Grain | Measures |
|---|---|---|
| `fct_rent_annual` | CMA x year x unit type | `avg_monthly_rent_cad` (apartments and rows, 3+ unit structures) |
| `fct_labour_monthly` | geography x month | employment (thousands), unemployment / participation / employment rate (%), seasonally adjusted 3-month moving average |
| `fct_earnings_monthly` | province x month | `avg_weekly_earnings_cad` (all employees, incl. overtime) |
| `fct_housing_starts_monthly` | province x month | starts, under construction, completions (all unit types, unadjusted) |
| `fct_building_permits` | Toronto permit (original revision) | issued date, dwelling units created, estimated cost |
| `fct_policy_rate_daily` | business day | `policy_rate_pct` |

## Marts
`mart_affordability` (CMA x year):

- `rent_to_income_pct = 12 x two_bed_rent_cad / (52 x avg_weekly_earnings_cad) x 100`.
  Rent is the average two-bedroom rent in the October survey; income is the **provincial**
  average weekly earnings of all employees, averaged over the calendar year (only years with
  12 months of data). It is a proxy: it is pre-tax, covers employees only, is provincial rather
  than CMA-level and is not household income. Compare it across CMAs and years; do not read it as
  the share of a real household's income.
- `rent_yoy_pct`: `LAG` over year. `rent_to_income_3y_avg_pct`: 3-year trailing mean.
  `rent_to_income_5y_change_pts`: percentage-point change vs 5 years earlier.
  `least_affordable_rank`: `RANK` within year (1 = highest share). `affordability_half`: `NTILE(2)`.
- Ottawa-Gatineau straddles Ontario/Quebec; it is mapped to Ontario earnings
  (assumption in `seeds/cma_crosswalk.csv`, **owner to review**).

`mart_toronto_activity` (month): permits issued, dwelling units created, estimated cost, rolling
12-month permit count, policy rate (month mean), Ontario housing starts.
The permit feed is a snapshot of *active* permits, so older years are understated (closed permits
drop out); do not read year-over-year changes as true building volume.
