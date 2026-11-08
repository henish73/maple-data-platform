-- CTEs: monthly CMA spine left-joined to labour data, flagging gaps.
with cmas as (
    select geography_key, cma_name from marts.dim_geography where geo_level = 'CMA'
),
months as (
    select distinct month_start from marts.fct_labour_monthly
),
spine as (
    select c.cma_name, c.geography_key, m.month_start from cmas c cross join months m
)
select
    s.cma_name,
    count(*) as spine_months,
    count(l.month_start) as months_with_data,
    count(*) - count(l.month_start) as gap_months
from spine s
left join marts.fct_labour_monthly l using (geography_key, month_start)
group by 1
order by gap_months desc, 1;
