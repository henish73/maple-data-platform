select
    {{ surrogate_key(['geo_name']) }} as geography_key,
    geo_name,
    geo_level,
    cma_name,
    province_name
from {{ ref('cma_crosswalk') }}
