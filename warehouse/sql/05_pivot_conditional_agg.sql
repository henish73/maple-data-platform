-- Pivot via conditional aggregation: unit types as columns, latest survey year.
select
    g.cma_name,
    r.year,
    max(case when unit_type = 'Bachelor units' then avg_monthly_rent_cad end) as bachelor,
    max(case when unit_type = 'One bedroom units' then avg_monthly_rent_cad end) as one_bed,
    max(case when unit_type = 'Two bedroom units' then avg_monthly_rent_cad end) as two_bed,
    max(case when unit_type = 'Three bedroom units' then avg_monthly_rent_cad end) as three_bed
from marts.fct_rent_annual r
join marts.dim_geography g using (geography_key)
where r.year = (select max(year) from marts.fct_rent_annual)
group by 1, 2
order by two_bed desc;
