-- Rent share of gross income should sit between 5% and 100%; outside means a join or unit bug.
select * from {{ ref('mart_affordability') }}
where rent_to_income_pct < 5 or rent_to_income_pct > 100
