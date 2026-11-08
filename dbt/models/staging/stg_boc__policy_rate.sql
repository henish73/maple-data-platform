-- Latest load per observation date; no joins.
select
    cast(obs_date as date) as obs_date,
    series_id,
    value as policy_rate_pct
from {{ source('raw', 'boc_policy_rate') }}
qualify row_number() over (partition by obs_date order by _load_date desc) = 1
