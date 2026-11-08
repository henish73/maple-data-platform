select
    strptime(ref_date || '-01', '%Y-%m-%d')::date as ref_month,
    geo as geo_name,
    characteristic,
    data_type,
    value,
    vector as vector_id
from {{ source('raw', 'statcan_lfs_cma') }}
qualify row_number() over (
    partition by ref_date, geo, characteristic, data_type order by _load_date desc
) = 1
