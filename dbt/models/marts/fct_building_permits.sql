-- Grain: one row per permit_num (original revision only; later revisions carry no new cost).
select
    permit_num,
    ward_grid,
    structure_type,
    status,
    application_date,
    issued_date,
    date_trunc('month', issued_date)::date as issued_month,
    dwelling_units_created,
    est_const_cost
from {{ ref('stg_toronto__permits') }}
qualify row_number() over (partition by permit_num order by revision_num asc) = 1
