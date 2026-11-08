-- Window functions: LAG YoY, rolling average, RANK, NTILE (also implemented in mart_affordability).
select
    cma_name,
    year,
    round(rent_to_income_pct, 1) as rent_to_income_pct,
    round(rent_yoy_pct, 1) as rent_yoy_pct,
    round(rent_to_income_3y_avg_pct, 1) as rent_to_income_3y_avg_pct,
    rank() over (partition by year order by rent_to_income_pct desc) as least_affordable_rank,
    ntile(2) over (partition by year order by rent_to_income_pct desc) as half
from marts.mart_affordability
where year >= 2019
order by year desc, least_affordable_rank;
