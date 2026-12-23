# Maple Data Platform

[![ci](https://github.com/henish73/maple-data-platform/actions/workflows/ci.yml/badge.svg)](https://github.com/henish73/maple-data-platform/actions/workflows/ci.yml) ![licence](https://img.shields.io/badge/licence-MIT-blue)

Live page: https://henishp.com/data/maple/

**An end-to-end analytics platform on public Canadian data: Python ingestion with schema contracts, a DuckDB warehouse, a tested and documented dbt star schema, Dagster orchestration, raw-layer data-quality checks, CI, and a Streamlit dashboard.** Open-source portfolio project (not a production system).

> Question it answers: *how affordable is rental housing relative to income and labour-market conditions across Toronto, Ottawa-Gatineau, Montréal, Vancouver, Calgary and Halifax, and how does Toronto's building activity line up with interest rates?*

## What the data says

Computed by `scripts/results.py` from the marts (snapshot loaded 2026-11-08; full output in [`docs/results.md`](docs/results.md)).

**1. The rent-to-income proxy rose in all six CMAs between 2015 and 2025, and rents outpaced earnings everywhere.**

| CMA | rent/income 2015 (%) | rent/income 2025 (%) | rent growth (%) | earnings growth (%) |
|:--|--:|--:|--:|--:|
| Vancouver | 34.8 | 41.8 | 71.9 | 43.4 |
| Halifax | 29.0 | 36.2 | 74.4 | 39.6 |
| Toronto | 30.8 | 35.2 | 59.0 | 39.1 |
| Calgary | 26.6 | 32.4 | 44.7 | 18.7 |
| Ottawa-Gatineau | 25.0 | 30.3 | 68.3 | 39.1 |
| Montréal | 20.2 | 24.7 | 77.1 | 44.9 |

Caveat: rent is the average two-bedroom rent (apartments and rows, 3+ unit structures, October survey); income is the *provincial* average weekly earnings of all employees. It is a proxy, not household income (see [`docs/data_dictionary.md`](docs/data_dictionary.md)). Ottawa-Gatineau is mapped to Ontario earnings, an assumption flagged for review.

**2. Montréal is the most affordable CMA on this proxy but had the largest rent growth (77.1%).** Same caveats; growth is in nominal dollars (not inflation adjusted).

**3. Toronto new-building permits and the policy rate, side by side** (no causal claim):

| year | policy rate avg (%) | Toronto new-building permits | dwelling units created |
|--:|--:|--:|--:|
| 2020 | 0.56 | 97 | 12330 |
| 2021 | 0.25 | 75 | 10690 |
| 2022 | 1.93 | 47 | 5816 |
| 2023 | 4.74 | 76 | 6543 |
| 2024 | 4.55 | 115 | 17165 |
| 2025 | 2.71 | 145 | 13759 |

Caveat: the Toronto feed is a snapshot of *active* permits (closed permits drop out), so counts for older years are understated and the year-to-year changes must not be read as true building volume.

Across the six CMAs, the correlation between annual average unemployment rate and rent YoY growth is -0.45 (n = 60 CMA-years, 2015 onward). That is descriptive only: labour data in this snapshot ends 2024-12 and the sample is small.

## Architecture

```mermaid
flowchart LR
  subgraph Sources
    A1[StatCan tables<br/>LFS, rents, starts, earnings]
    A2[Toronto Open Data<br/>CKAN permits]
    A3[Bank of Canada<br/>Valet policy rate]
  end
  subgraph Ingest[Python: maple_ingest]
    B1[httpx + retry] --> B2[pandera contract<br/>strict schema] --> B3[Parquet by load_date<br/>+ DuckDB raw.*]
  end
  subgraph Quality
    Q1[13 raw expectations]
    Q2[52 dbt tests<br/>+ source freshness]
  end
  subgraph dbt[dbt on DuckDB]
    D1[staging<br/>6 views] --> D2[marts<br/>star schema + 2 analytical marts]
  end
  O[Dagster<br/>assets, daily schedule,<br/>retries, failure sensor]
  S[Streamlit dashboard]
  CI[GitHub Actions<br/>ruff, sqlfluff, pytest,<br/>dbt build on sample data]
  A1 & A2 & A3 --> B1
  B3 --> Q1 -- "blocks dbt on failure (Dagster)" --> D1
  D2 --> Q2
  D2 --> S
  O -. orchestrates .-> B1
  O -. orchestrates .-> D1
  CI -. verifies .-> dbt
```

![Streamlit dashboard: rent as a share of income by city, 2015 to 2025](docs/images/dashboard.png)

More detail: [`docs/architecture.md`](docs/architecture.md) (layers and ER diagram), [`docs/decisions/0001-grain.md`](docs/decisions/0001-grain.md) (grain ADR), [`docs/data_quality.md`](docs/data_quality.md), [`docs/runbook.md`](docs/runbook.md), [`docs/orchestration.md`](docs/orchestration.md) (why Dagster and Airflow both exist).

## Tools

| Tool | Purpose |
|---|---|
| Python 3.12, httpx, pandas, pyarrow | Extraction (retry/backoff), Parquet raw files |
| pandera | Schema contracts that fail loudly on drift |
| DuckDB | Warehouse (raw / staging / marts schemas) |
| dbt-core + dbt-duckdb | Staging and marts, 52 data tests, freshness, docs, exposure |
| Dagster + dagster-dbt | Asset graph raw -> staging -> marts, schedule, retries, failure sensor |
| Streamlit + Plotly | Dashboard over the marts |
| pytest, ruff, sqlfluff | 12 tests (including the quality-gate tests), Python and SQL linting |
| GitHub Actions | Lint, tests, load sample data, quality checks, `dbt build`, `dbt docs` |
| Postgres 16 (compose file) and BigQuery (profile) | Configured targets, **not run/verified** here |

## Quick start

```bash
python -m venv .venv && . .venv/bin/activate        # Windows: .venv\Scripts\activate
make install
make ingest quality dbt-build                       # live download ~10 s, dbt build ~2 s
make test
make dash                                           # http://localhost:8501
make dagster                                        # http://localhost:3000
```

No network? `make sample quality dbt-build` loads the committed snapshot in `sample_data/` (about 460 KB of Parquet) instead. Windows without `make`: run the commands in the Makefile directly (`python -m maple_ingest.cli ingest`, then `cd dbt && dbt build --profiles-dir .`).

Verified results of a real run (2026-11-08): ingest loaded 3,077 / 28,476 / 4,992 / 56,546 / 47,432 / 2,718 rows into the six raw tables; 13/13 raw checks passed; `dbt build` PASS=69 (10 table models, 6 views, 1 seed, 52 tests); `pytest` 10 passed; the Dagster in-process run materialised 24 assets successfully. Re-run on a clean clone on 2026-12-06 with the quality gate added: 13/13 checks, `dbt build` PASS=69, `pytest` 12 passed (see `metrics_evidence.md`).

## Data sources and licences

Statistics Canada (Open Government Licence - Canada; tables 14-10-0380-01, 34-10-0133-01 and 34-10-0135-01 are CMHC-sourced), City of Toronto Open Data (Open Government Licence - Toronto), Bank of Canada Valet API (Bank of Canada terms). Table IDs, URLs and retrieval dates are in [`docs/data_sources.md`](docs/data_sources.md). Contains information licensed under the Open Government Licence - Canada / Toronto.

## Data model

Star schema: `dim_date`, `dim_geography` and six facts (`fct_rent_annual`, `fct_labour_monthly`, `fct_earnings_monthly`, `fct_housing_starts_monthly`, `fct_building_permits`, `fct_policy_rate_daily`), plus `mart_affordability` (CMA-year; window functions `LAG`, rolling `AVG`, `RANK`, `NTILE`) and `mart_toronto_activity`. Grain of every fact and the rationale for an annual affordability mart are in the ADR.

## SQL showcase

[`warehouse/sql/`](warehouse/sql): CTE spine with gap detection, window functions, gaps-and-islands (runs of years above 30%), anti-join with `NOT EXISTS`, pivot via conditional aggregation, and sessionisation of permit bursts. All six run against the marts.

## Orchestration

`orchestration/maple_dagster/definitions.py`: six raw assets (each retried up to 3 times, 30 s delay), a quality asset that fails the run on any failed expectation, dbt assets from the manifest (every staging model depends on the quality asset through a custom translator, so a failed check stops dbt; `tests/test_quality_gate.py` forces a failure and asserts no dbt asset runs), a daily 06:00 America/Toronto schedule, and a `run_failure_sensor` that appends to `logs/alerts.log`. Reruns replace the same `load_date` partition, so they are idempotent.

## Limitations (honest scope)

- Single-node, local DuckDB. Not a production deployment; no cloud warehouse run.
- Income is a provincial proxy; rent is annual, so the affordability mart is annual.
- The LFS CMA table in this snapshot ends 2024-12; Toronto permits are an active-permit snapshot.
- Postgres and BigQuery targets are configuration only. The SQL uses DuckDB features (`QUALIFY`, `strptime`) and would need porting.
- No Power BI report, no LLM "ask your data" layer, no streaming module, no performance (EXPLAIN) notes yet.
- Not covered by this project: Spark/Databricks, Kafka, Terraform, Azure Data Factory, Tableau/Looker.

## Skills demonstrated

Python packaging and CLI design, API and bulk-file ingestion, schema contracts, idempotent partitioned loads, dimensional modelling and grain decisions, advanced SQL (windows, islands, anti-joins, pivots, sessionisation), dbt (sources, freshness, tests, exposures, docs), Dagster orchestration, data-quality engineering, GitHub Actions CI, dashboarding, documentation and ADRs.

## Roadmap

BigQuery prod target and Power BI/Metabase report (need owner accounts), Postgres target run, ask-your-data text-to-SQL with evals, EXPLAIN performance notes, streaming-lite module.

Author: Henish Patel. Licence: MIT.
