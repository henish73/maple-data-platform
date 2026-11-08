-- One row per permit revision, latest load wins. Numeric/date casts are tolerant (try_cast).
select
    permit_num,
    revision_num,
    structure_type,
    ward_grid,
    try_cast(application_date as date) as application_date,
    try_cast(issued_date as date) as issued_date,
    status,
    coalesce(try_cast(dwelling_units_created as integer), 0) as dwelling_units_created,
    try_cast(est_const_cost as double) as est_const_cost
from {{ source('raw', 'toronto_permits') }}
qualify row_number() over (
    partition by permit_num, revision_num order by _load_date desc
) = 1
