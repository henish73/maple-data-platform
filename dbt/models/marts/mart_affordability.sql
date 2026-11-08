-- Grain: CMA x year (rent is an annual October survey).
-- rent_to_income_pct = 12 x average monthly rent / (52 x provincial average weekly earnings).
-- Income is a PROVINCIAL PROXY (all employees, pre-tax); see docs/data_dictionary.md.
with income as (
    select
        g.province_name,
        extract(year from e.month_start)::integer as year,
        avg(e.avg_weekly_earnings_cad) as avg_weekly_earnings_cad,
        count(*) as earnings_months
    from {{ ref('fct_earnings_monthly') }} e
    join {{ ref('dim_geography') }} g using (geography_key)
    group by 1, 2
    having count(*) = 12
),
unemployment as (
    select
        l.geography_key,
        extract(year from l.month_start)::integer as year,
        avg(l.unemployment_rate_pct) as avg_unemployment_rate_pct
    from {{ ref('fct_labour_monthly') }} l
    group by 1, 2
),
rate as (
    select extract(year from date_day)::integer as year, avg(policy_rate_pct) as avg_policy_rate_pct
    from {{ ref('fct_policy_rate_daily') }}
    group by 1
),
base as (
    select
        g.cma_name,
        g.province_name,
        r.year,
        r.avg_monthly_rent_cad as two_bed_rent_cad,
        i.avg_weekly_earnings_cad,
        12 * r.avg_monthly_rent_cad / (52 * i.avg_weekly_earnings_cad) * 100 as rent_to_income_pct,
        u.avg_unemployment_rate_pct,
        p.avg_policy_rate_pct
    from {{ ref('fct_rent_annual') }} r
    join {{ ref('dim_geography') }} g using (geography_key)
    join income i on i.province_name = g.province_name and i.year = r.year
    left join unemployment u on u.geography_key = r.geography_key and u.year = r.year
    left join rate p on p.year = r.year
    where r.unit_type = 'Two bedroom units'
)
select
    *,
    two_bed_rent_cad / nullif(lag(two_bed_rent_cad) over w, 0) * 100 - 100 as rent_yoy_pct,
    avg(rent_to_income_pct) over (
        partition by cma_name order by year rows between 2 preceding and current row
    ) as rent_to_income_3y_avg_pct,
    rent_to_income_pct - lag(rent_to_income_pct, 5) over w as rent_to_income_5y_change_pts,
    rank() over (partition by year order by rent_to_income_pct desc) as least_affordable_rank,
    ntile(2) over (partition by year order by rent_to_income_pct desc) as affordability_half
from base
window w as (partition by cma_name order by year)
