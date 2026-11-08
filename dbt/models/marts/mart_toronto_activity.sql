-- Grain: month. Toronto new-building permits issued vs policy rate and Ontario starts.
with permits as (
    select
        issued_month as month_start,
        count(*) as permits_issued,
        sum(dwelling_units_created) as dwelling_units_created,
        sum(est_const_cost) as est_const_cost_cad
    from {{ ref('fct_building_permits') }}
    where issued_month is not null
    group by 1
),
rate as (
    select date_trunc('month', date_day)::date as month_start, avg(policy_rate_pct) as policy_rate_pct
    from {{ ref('fct_policy_rate_daily') }}
    group by 1
),
ont as (
    select s.month_start, s.housing_starts as ontario_housing_starts
    from {{ ref('fct_housing_starts_monthly') }} s
    join {{ ref('dim_geography') }} g using (geography_key)
    where g.geo_name = 'Ontario'
)
select
    p.month_start,
    p.permits_issued,
    p.dwelling_units_created,
    p.est_const_cost_cad,
    sum(p.permits_issued) over (order by p.month_start rows between 11 preceding and current row)
        as permits_rolling_12m,
    r.policy_rate_pct,
    o.ontario_housing_starts
from permits p
left join rate r using (month_start)
left join ont o using (month_start)
