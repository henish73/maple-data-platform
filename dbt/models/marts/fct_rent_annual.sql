-- Grain: one row per CMA x survey year x unit type (apartments+row, 3+ units structures).
select
    g.geography_key,
    r.ref_year as year,
    r.unit_type,
    r.avg_monthly_rent_cad
from {{ ref('stg_statcan__rent') }} r
join {{ ref('dim_geography') }} g on g.geo_name = r.geo_name and g.geo_level = 'CMA'
where r.structure_type = 'Row and apartment structures of three units and over'
  and r.avg_monthly_rent_cad is not null
