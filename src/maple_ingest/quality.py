"""Expectation-style data-quality checks on the RAW layer (runs before dbt).

Each check is (name, sql returning the number of violating rows). Zero violations = pass.
dbt tests then guard the mart layer; see docs/data_quality.md.
"""

from __future__ import annotations

from dataclasses import dataclass

import duckdb

CHECKS: list[tuple[str, str]] = [
    ("boc: policy rate within 0-30%", "SELECT count(*) FROM raw.boc_policy_rate WHERE value < 0 OR value > 30"),
    ("boc: no duplicate obs_date per load", "SELECT count(*) FROM (SELECT obs_date, _load_date FROM raw.boc_policy_rate GROUP BY ALL HAVING count(*) > 1)"),
    ("boc: no future dates", "SELECT count(*) FROM raw.boc_policy_rate WHERE CAST(obs_date AS DATE) > current_date"),
    ("lfs: unemployment rate between 0 and 100", "SELECT count(*) FROM raw.statcan_lfs_cma WHERE characteristic = 'Unemployment rate' AND (value < 0 OR value > 100)"),
    ("lfs: vector id not null", "SELECT count(*) FROM raw.statcan_lfs_cma WHERE vector IS NULL"),
    ("lfs: ref_date is YYYY-MM", "SELECT count(*) FROM raw.statcan_lfs_cma WHERE NOT regexp_matches(ref_date, '^\\d{4}-\\d{2}$')"),
    ("rent: average rent positive when present", "SELECT count(*) FROM raw.statcan_rent WHERE value IS NOT NULL AND value <= 0"),
    ("rent: ref_date is YYYY", "SELECT count(*) FROM raw.statcan_rent WHERE NOT regexp_matches(ref_date, '^\\d{4}$')"),
    ("starts: no negative counts", "SELECT count(*) FROM raw.statcan_housing_starts WHERE value < 0"),
    ("earnings: weekly earnings positive", "SELECT count(*) FROM raw.statcan_earnings WHERE estimate LIKE 'Average weekly earnings including overtime for all employees' AND value <= 0"),
    ("permits: permit_num not null", "SELECT count(*) FROM raw.toronto_permits WHERE permit_num IS NULL"),
    ("permits: issued_date not before 1990", "SELECT count(*) FROM raw.toronto_permits WHERE issued_date IS NOT NULL AND issued_date < '1990-01-01'"),
    ("all tables non-empty", "SELECT count(*) FROM (SELECT 'x' WHERE (SELECT count(*) FROM raw.boc_policy_rate) = 0 OR (SELECT count(*) FROM raw.statcan_lfs_cma) = 0 OR (SELECT count(*) FROM raw.statcan_rent) = 0)"),
]


@dataclass
class Result:
    name: str
    violations: int

    @property
    def passed(self) -> bool:
        return self.violations == 0


def run_checks(con: duckdb.DuckDBPyConnection) -> list[Result]:
    return [Result(n, int(con.execute(sql).fetchall()[0][0])) for n, sql in CHECKS]


def report(results: list[Result]) -> str:
    lines = [f"{'PASS' if r.passed else 'FAIL'}  {r.name}  (violations={r.violations})" for r in results]
    ok = sum(r.passed for r in results)
    lines.append(f"{ok}/{len(results)} checks passed")
    return "\n".join(lines)
