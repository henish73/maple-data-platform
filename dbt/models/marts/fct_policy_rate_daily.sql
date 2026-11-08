-- Grain: one row per business day.
select
    obs_date as date_day,
    policy_rate_pct
from {{ ref('stg_boc__policy_rate') }}
