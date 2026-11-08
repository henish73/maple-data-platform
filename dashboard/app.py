"""Streamlit dashboard over the dbt marts (DuckDB, read-only)."""

from __future__ import annotations

import os
from pathlib import Path

import duckdb
import plotly.express as px
import streamlit as st

DB = Path(os.environ.get("MAPLE_DB_PATH", Path(__file__).resolve().parents[1] / "data/warehouse/maple.duckdb"))

st.set_page_config(page_title="Maple Data Platform", layout="wide")


@st.cache_data
def q(sql: str):
    con = duckdb.connect(str(DB), read_only=True)
    try:
        return con.execute(sql).df()
    finally:
        con.close()


st.title("Canadian housing affordability, labour and building activity")
st.caption(
    "Sources: Statistics Canada (Open Government Licence - Canada), CMHC data via StatCan, "
    "Bank of Canada Valet, City of Toronto Open Data. Income is a provincial proxy."
)

aff = q("select * from marts.mart_affordability order by cma_name, year")
cmas = sorted(aff["cma_name"].unique())
pick = st.multiselect("CMAs", cmas, default=cmas)
years = st.slider("Years", int(aff.year.min()), int(aff.year.max()), (2015, int(aff.year.max())))
f = aff[aff.cma_name.isin(pick) & aff.year.between(*years)]

latest = int(aff.year.max())
cols = st.columns(3)
top = aff[aff.year == latest].sort_values("rent_to_income_pct", ascending=False).iloc[0]
cols[0].metric(f"Least affordable CMA ({latest})", top.cma_name, f"{top.rent_to_income_pct:.1f}% of income")
cols[1].metric("Avg 2-bed rent, focus CMAs", f"${aff[aff.year == latest].two_bed_rent_cad.mean():,.0f}")
cols[2].metric("Policy rate (latest year avg)", f"{aff[aff.year == latest].avg_policy_rate_pct.iloc[0]:.2f}%")

t1, t2, t3 = st.tabs(["Affordability", "Labour vs rent", "Toronto building activity"])
with t1:
    st.plotly_chart(
        px.line(f, x="year", y="rent_to_income_pct", color="cma_name",
                labels={"rent_to_income_pct": "2-bed rent as % of provincial avg weekly earnings"}),
        use_container_width=True,
    )
    st.dataframe(f[["cma_name", "year", "two_bed_rent_cad", "rent_to_income_pct", "rent_yoy_pct",
                    "rent_to_income_3y_avg_pct", "least_affordable_rank"]], use_container_width=True)
with t2:
    st.plotly_chart(
        px.scatter(f, x="avg_unemployment_rate_pct", y="rent_yoy_pct", color="cma_name", hover_data=["year"],
                   labels={"avg_unemployment_rate_pct": "Avg unemployment rate (%)", "rent_yoy_pct": "Rent YoY (%)"}),
        use_container_width=True,
    )
with t3:
    act = q("select * from marts.mart_toronto_activity where month_start >= '2012-01-01' order by month_start")
    st.plotly_chart(px.bar(act, x="month_start", y="permits_issued",
                           title="Toronto new-building permits issued per month (active-permit snapshot)"),
                    use_container_width=True)
    st.plotly_chart(px.line(act, x="month_start", y="policy_rate_pct", title="Bank of Canada policy rate (%)"),
                    use_container_width=True)
