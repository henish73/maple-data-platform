select
    strptime(ref_date || '-01', '%Y-%m-%d')::date as ref_month,
    geo as geo_name,
    estimate as measure,
    unit_type,
    seasonal_adjustment,
    value,
    vector as vector_id
from {{ source('raw', 'statcan_housing_starts') }}
qualify row_number() over (
    partition by ref_date, geo, estimate, unit_type, seasonal_adjustment order by _load_date desc
) = 1
