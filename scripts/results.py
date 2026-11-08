"""Compute the README 'What the data says' numbers straight from the marts (no hand-typed figures)."""

import duckdb

from maple_ingest import config

con = duckdb.connect(str(config.DB_PATH), read_only=True)


def df(sql):
    return con.execute(sql).df()


first, last = 2015, int(con.execute("select max(year) from marts.mart_affordability").fetchall()[0][0])
t = df(f"""
select a.cma_name as cma,
       round(a.rent_to_income_pct, 1) as "rent/income {first} (%)",
       round(b.rent_to_income_pct, 1) as "rent/income {last} (%)",
       round(b.two_bed_rent_cad / a.two_bed_rent_cad * 100 - 100, 1) as "rent growth (%)",
       round(b.avg_weekly_earnings_cad / a.avg_weekly_earnings_cad * 100 - 100, 1) as "earnings growth (%)"
from marts.mart_affordability a join marts.mart_affordability b using (cma_name)
where a.year = {first} and b.year = {last}
order by b.rent_to_income_pct desc
""")
print(f"### Affordability proxy {first} vs {last}\n")
print(t.to_markdown(index=False))
r = df("""
select year, round(avg_policy_rate_pct, 2) as "policy rate avg (%)"
from marts.mart_affordability where year >= 2019 group by all order by year""")
p = df("""
select extract(year from month_start)::int as year, sum(permits_issued)::int as "Toronto new-building permits issued",
       sum(dwelling_units_created)::int as "dwelling units created"
from marts.mart_toronto_activity where month_start >= '2019-01-01' group by 1 order by 1""")
print("\n### Policy rate vs Toronto permits (active-permit snapshot)\n")
print(r.merge(p, on="year", how="left").to_markdown(index=False))
c = con.execute("select round(corr(avg_unemployment_rate_pct, rent_yoy_pct), 2), count(*) "
                "from marts.mart_affordability where year >= 2015 and avg_unemployment_rate_pct is not null").fetchall()[0]
print(f"\nCorrelation between annual avg unemployment rate and rent YoY, six CMAs, 2015+: {c[0]} (n={c[1]} CMA-years)")
