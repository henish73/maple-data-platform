# Metrics evidence

How each number in public text was measured. Public Canadian data only. Run on a clean clone of branch `feat/claude-code-T-0059-quality-gate` on 2026-12-06, offline, with the committed `sample_data/` snapshot (load_date 2026-11-08), new virtualenv.

| Claim | Command | Result |
|---|---|---|
| Raw rows loaded | `python -m maple_ingest.cli load-sample` | boc_policy_rate 3077, statcan_lfs_cma 28476, statcan_rent 4992, statcan_housing_starts 56546, statcan_earnings 47432, toronto_permits 2718 |
| 13 raw quality checks | `python -m maple_ingest.cli quality` | `13/13 checks passed` |
| dbt build | `cd dbt && dbt build --profiles-dir . --no-partial-parse` | `Done. PASS=69 WARN=0 ERROR=0 SKIP=0 NO-OP=1 TOTAL=70` |
| Tests | `python -m pytest -q` | `12 passed in 94.15s` (10 earlier plus 2 gate tests) |
| Quality gate blocks dbt | `tests/test_quality_gate.py::test_failed_check_blocks_dbt` | a forced failed check ends the run as failed and no staging or marts asset is materialized |
| Every staging model depends on the check | `tests/test_quality_gate.py::test_every_staging_model_depends_on_quality_check` | passes for all 6 staging assets |

| Dashboard screenshot | `streamlit run dashboard/app.py`, headless Chrome, 1280 px wide | `docs/images/dashboard.png`, built from the committed sample snapshot (public StatCan, CMHC, Bank of Canada, City of Toronto data) |
| Airflow DAG local run | `airflow dags test maple_daily 2026-12-06 --conf '{"mode": "sample"}'` in `apache/airflow:2.10.5-python3.11` (Docker), clean clone of branch `feat/claude-code-T-0060-airflow-dag` | 8 tasks ran in order (6 ingests, `raw_quality_checks`, `dbt_build`); `dbt_build` printed `PASS=69 WARN=0 ERROR=0 TOTAL=70`; `DagRun ... state=success` |

## Not verified
- Airflow gate on a failing check: not run. Only the passing run is recorded.
- The 24 Dagster assets and the live download (`make ingest`): not re-run on 2026-12-06 (offline).
