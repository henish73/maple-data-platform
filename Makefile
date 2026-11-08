# Targets assume the virtualenv is active (or `python`/`dbt` on PATH). Works with GNU make.
PY ?= python
DBT = cd dbt && dbt
DBT_ARGS = --profiles-dir .

.PHONY: install up ingest sample quality dbt-build test lint docs dash dagster pipeline clean

install:            ## install package + all extras
	$(PY) -m pip install -e ".[dev,dbt,dash,orchestration]"

up:                 ## optional Postgres for the `pg` dbt target (needs Docker)
	docker compose up -d postgres

ingest:             ## download public data, validate contracts, load raw layer
	$(PY) -m maple_ingest.cli ingest

sample:             ## offline: load the committed sample_data/ snapshot (used by CI)
	$(PY) -m maple_ingest.cli load-sample

quality:            ## raw-layer expectations
	$(PY) -m maple_ingest.cli quality

dbt-build:          ## seed + models + tests
	$(DBT) build $(DBT_ARGS)

docs:               ## dbt docs site -> dbt/target/index.html
	$(DBT) docs generate $(DBT_ARGS)

test:               ## unit tests
	$(PY) -m pytest -q

lint:
	$(PY) -m ruff check .
	sqlfluff lint dbt/models dbt/tests warehouse/sql --dialect duckdb

pipeline:           ## Dagster: materialize everything once, in-process
	$(PY) scripts/run_pipeline_once.py

dagster:            ## Dagster UI on http://localhost:3000
	cd orchestration && dagster dev -m maple_dagster

dash:               ## Streamlit dashboard on http://localhost:8501
	streamlit run dashboard/app.py

clean:
	rm -rf data/raw data/warehouse dbt/target dbt/logs
