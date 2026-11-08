select * from {{ ref('fct_building_permits') }}
where issued_date > current_date + interval 1 day
