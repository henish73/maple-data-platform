select * from {{ ref('fct_labour_monthly') }}
where unemployment_rate_pct < 0 or unemployment_rate_pct > 100
