"""Loaders: validated frame -> partitioned Parquet + DuckDB raw schema (idempotent)."""

from __future__ import annotations

import logging
from pathlib import Path

import duckdb
import pandas as pd

from maple_ingest import config
from maple_ingest.contracts import validate

log = logging.getLogger("maple.load")


def connect(db_path: Path | str | None = None) -> duckdb.DuckDBPyConnection:
    path = Path(db_path or config.DB_PATH)
    path.parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(path))
    con.execute("CREATE SCHEMA IF NOT EXISTS raw")
    return con


def stamp(df: pd.DataFrame, source: str, load_date: str) -> pd.DataFrame:
    out = df.copy()
    out["_load_date"] = load_date
    out["_source"] = source
    return out


def write_parquet(df: pd.DataFrame, name: str, load_date: str, raw_dir: Path | None = None) -> Path:
    """Partition replace: data/raw/<name>/load_date=<d>/part.parquet is overwritten."""
    part = Path(raw_dir or config.RAW_DIR) / name / f"load_date={load_date}"
    part.mkdir(parents=True, exist_ok=True)
    target = part / "part.parquet"
    df.to_parquet(target, index=False)
    return target


def load_frame(
    con: duckdb.DuckDBPyConnection,
    name: str,
    df: pd.DataFrame,
    source: str,
    load_date: str | None = None,
    raw_dir: Path | None = None,
) -> int:
    """Validate against the contract, write Parquet, replace this load_date's partition."""
    load_date = load_date or config.today()
    framed = validate(name, stamp(df, source, load_date))
    write_parquet(framed, name, load_date, raw_dir)
    con.register("_incoming", framed)
    con.execute(f"CREATE TABLE IF NOT EXISTS raw.{name} AS SELECT * FROM _incoming WHERE 1=0")
    con.execute("BEGIN")
    con.execute(f"DELETE FROM raw.{name} WHERE _load_date = ?", [load_date])
    con.execute(f"INSERT INTO raw.{name} SELECT * FROM _incoming")
    con.execute("COMMIT")
    con.unregister("_incoming")
    n = len(framed)
    log.info("loaded %s rows into raw.%s (load_date=%s)", n, name, load_date)
    return n


def load_parquet_dir(con: duckdb.DuckDBPyConnection, name: str, parquet: Path) -> int:
    """Load a committed sample Parquet file (used by CI and offline demos)."""
    df = pd.read_parquet(parquet)
    load_date = str(df["_load_date"].iloc[0])
    return load_frame(con, name, df.drop(columns=["_load_date", "_source"]),
                      str(df["_source"].iloc[0]), load_date)
