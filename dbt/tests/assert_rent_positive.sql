select * from {{ ref('fct_rent_annual') }} where avg_monthly_rent_cad <= 0
