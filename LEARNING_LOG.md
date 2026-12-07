# Learning log

## 2026-12-06: make the quality check a blocking gate (T-0059)
What: the Dagster quality asset already failed on a bad check, but dbt staging models depended on the raw tables directly, so dbt could run anyway. I added a `DagsterDbtTranslator` that adds `raw_quality_checks` as a dependency to every dbt node that reads a raw source.
Why: a quality check that does not stop the next step does not protect the marts.
What breaks: a new dbt source that is not under the `raw` key prefix would skip the gate. Seeds and `dim_date` have no raw parent, so they run without it, which is fine because they do not read raw data.
Alternative: run the checks as dbt tests on sources. That checks after loading, but it does not stop an earlier load step and it hides the check from the Dagster graph.
Found out by printing the asset graph: staging nodes listed only `raw/...` as parents.

## 2026-12-06: Airflow DAG beside Dagster (T-0060)
What: one Airflow DAG `maple_daily` with the same flow as the Dagster job: six ingest tasks, a quality gate task, then `dbt build`. Run once with `airflow dags test` in Docker.
Why: Dagster models assets and Airflow models tasks. Having both shows the difference, and Airflow is the tool many postings name.
What breaks: the first run failed because my pip install used `--user` inside the image's virtualenv, so `maple_ingest` was missing and the ingest task retried and failed. DuckDB has one writer, so the ingest tasks must run in a chain. Airflow does not run on Windows, so the local run needs Docker.
Alternative: one task per dbt model with `astronomer-cosmos`. More detail in the graph, one more dependency and more to explain.
