-- Sessionization: Toronto "permit bursts" - permits issued within 14 days of the previous one.
with ordered as (
    select permit_num, issued_date,
           issued_date - lag(issued_date) over (order by issued_date, permit_num) as gap_days
    from marts.fct_building_permits
    where issued_date is not null
),
sessions as (
    select *, sum(case when gap_days is null or gap_days > 14 then 1 else 0 end)
              over (order by issued_date, permit_num) as burst_id
    from ordered
)
select burst_id, min(issued_date) as started, max(issued_date) as ended, count(*) as permits
from sessions
group by burst_id
order by permits desc
limit 10;
