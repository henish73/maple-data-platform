select
    strptime(ref_date || '-01', '%Y-%m-%d')::date as ref_month,
    geo as geo_name,
    estimate as measure,
    value,
    vector as vector_id
from {{ source('raw', 'statcan_earnings') }}
qualify row_number() over (
    partition by ref_date, geo, estimate order by _load_date desc
) = 1
