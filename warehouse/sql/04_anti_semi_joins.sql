-- Anti join: CMA-years with rent data but no matching provincial income (NOT EXISTS).
select r.year, g.cma_name
from marts.fct_rent_annual r
join marts.dim_geography g using (geography_key)
where r.unit_type = 'Two bedroom units'
  and not exists (
      select 1 from marts.mart_affordability a
      where a.cma_name = g.cma_name and a.year = r.year
  )
order by r.year, g.cma_name
limit 20;
