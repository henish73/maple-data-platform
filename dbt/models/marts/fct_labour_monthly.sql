-- Grain: one row per geography (CMA or Canada) x month. Seasonally adjusted 3-month moving average.
select
    g.geography_key,
    l.ref_month as month_start,
    max(case when characteristic = 'Employment' then value end) as employment_thousands,
    max(case when characteristic = 'Unemployment rate' then value end) as unemployment_rate_pct,
    max(case when characteristic = 'Participation rate' then value end) as participation_rate_pct,
    max(case when characteristic = 'Employment rate' then value end) as employment_rate_pct
from {{ ref('stg_statcan__lfs') }} l
join {{ ref('dim_geography') }} g on g.geo_name = l.geo_name
where l.data_type = 'Seasonally adjusted'
group by 1, 2
