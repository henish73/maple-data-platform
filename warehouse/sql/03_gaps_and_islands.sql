-- Gaps and islands: runs of consecutive years where the rent-to-income share exceeded 30%.
with flagged as (
    select cma_name, year from marts.mart_affordability where rent_to_income_pct > 30
),
grouped as (
    select cma_name, year, year - row_number() over (partition by cma_name order by year) as island
    from flagged
)
select cma_name, min(year) as from_year, max(year) as to_year, count(*) as years_above_30pct
from grouped
group by cma_name, island
order by cma_name, from_year;
