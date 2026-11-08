-- Grain: one row per province/Canada x month. Income proxy source (provincial, not CMA).
select
    g.geography_key,
    e.ref_month as month_start,
    e.value as avg_weekly_earnings_cad
from {{ ref('stg_statcan__earnings') }} e
join {{ ref('dim_geography') }} g on g.geo_name = e.geo_name
where e.measure = 'Average weekly earnings including overtime for all employees'
  and e.value is not null
