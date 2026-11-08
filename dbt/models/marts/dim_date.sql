select
    d::date as date_day,
    cast(strftime(d, '%Y%m%d') as integer) as date_key,
    date_trunc('month', d)::date as month_start,
    extract(year from d)::integer as year,
    extract(quarter from d)::integer as quarter,
    extract(month from d)::integer as month,
    monthname(d) as month_name,
    dayofweek(d) in (0, 6) as is_weekend,
    d = last_day(d) as is_month_end
from generate_series(date '2005-01-01', date '2027-12-31', interval 1 day) as t(d)
