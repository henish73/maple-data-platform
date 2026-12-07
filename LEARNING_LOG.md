# Learning log

## 2026-12-06: make the quality check a blocking gate (T-0059)
What: the Dagster quality asset already failed on a bad check, but dbt staging models depended on the raw tables directly, so dbt could run anyway. I added a `DagsterDbtTranslator` that adds `raw_quality_checks` as a dependency to every dbt node that reads a raw source.
Why: a quality check that does not stop the next step does not protect the marts.
What breaks: a new dbt source that is not under the `raw` key prefix would skip the gate. Seeds and `dim_date` have no raw parent, so they run without it, which is fine because they do not read raw data.
Alternative: run the checks as dbt tests on sources. That checks after loading, but it does not stop an earlier load step and it hides the check from the Dagster graph.
Found out by printing the asset graph: staging nodes listed only `raw/...` as parents.
