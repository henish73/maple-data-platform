-- Grain: one row per province/Canada x month. All unit types combined, unadjusted.
select
    g.geography_key,
    h.ref_month as month_start,
    max(case when measure = 'Housing starts' then value end) as housing_starts,
    max(case when measure = 'Housing under construction' then value end) as under_construction,
    max(case when measure = 'Housing completions' then value end) as completions
from {{ ref('stg_statcan__housing_starts') }} h
join {{ ref('dim_geography') }} g on g.geo_name = h.geo_name
where h.unit_type = 'Total units' and h.seasonal_adjustment = 'Unadjusted'
group by 1, 2
