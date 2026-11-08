select
    cast(ref_date as integer) as ref_year,
    geo as geo_name,
    structure_type,
    unit_type,
    value as avg_monthly_rent_cad,
    vector as vector_id
from {{ source('raw', 'statcan_rent') }}
qualify row_number() over (
    partition by ref_date, geo, structure_type, unit_type order by _load_date desc
) = 1
