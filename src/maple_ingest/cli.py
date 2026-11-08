"""`maple` command line: ingest | load-sample | quality | export-sample."""

from __future__ import annotations

import argparse
import logging
import sys

from maple_ingest import config, loaders, quality
from maple_ingest.sources import boc, statcan, toronto

log = logging.getLogger("maple")

SOURCES = {
    "boc_policy_rate": ("bankofcanada.ca Valet V39079", boc.extract),
    "statcan_lfs_cma": ("statcan 14-10-0380-01", lambda: statcan.extract("statcan_lfs_cma")),
    "statcan_rent": ("statcan 34-10-0133-01", lambda: statcan.extract("statcan_rent")),
    "statcan_housing_starts": ("statcan 34-10-0135-01", lambda: statcan.extract("statcan_housing_starts")),
    "statcan_earnings": ("statcan 14-10-0222-01", lambda: statcan.extract("statcan_earnings")),
    "toronto_permits": ("open.toronto.ca building-permits-active-permits", toronto.extract),
}


def ingest(only: list[str] | None = None) -> dict[str, int]:
    con = loaders.connect()
    counts = {}
    for name, (source, fn) in SOURCES.items():
        if only and name not in only:
            continue
        log.info("extracting %s", name)
        counts[name] = loaders.load_frame(con, name, fn(), source)
    con.close()
    return counts


def load_sample() -> dict[str, int]:
    con = loaders.connect()
    counts = {}
    for name in SOURCES:
        counts[name] = loaders.load_parquet_dir(con, name, config.SAMPLE_DIR / f"{name}.parquet")
    con.close()
    return counts


def export_sample() -> None:
    """Snapshot the current raw tables into sample_data/ (small, committed, used by CI)."""
    con = loaders.connect()
    config.SAMPLE_DIR.mkdir(exist_ok=True)
    for name in SOURCES:
        target = (config.SAMPLE_DIR / f"{name}.parquet").as_posix()
        con.execute(
            f"COPY (SELECT * FROM raw.{name} WHERE _load_date = (SELECT max(_load_date) FROM raw.{name})) "
            f"TO '{target}' (FORMAT PARQUET, COMPRESSION ZSTD)"
        )
    con.close()


def run_quality() -> int:
    con = loaders.connect()
    results = quality.run_checks(con)
    con.close()
    print(quality.report(results))
    return 0 if all(r.passed for r in results) else 1


def main(argv: list[str] | None = None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")
    p = argparse.ArgumentParser(prog="maple")
    sub = p.add_subparsers(dest="cmd", required=True)
    pi = sub.add_parser("ingest", help="download public data and load raw layer")
    pi.add_argument("--only", nargs="*", choices=list(SOURCES))
    sub.add_parser("load-sample", help="load committed sample_data/ (offline, used by CI)")
    sub.add_parser("export-sample", help="write current raw tables to sample_data/")
    sub.add_parser("quality", help="run raw-layer data quality checks")
    args = p.parse_args(argv)
    if args.cmd == "ingest":
        print(ingest(args.only))
    elif args.cmd == "load-sample":
        print(load_sample())
    elif args.cmd == "export-sample":
        export_sample()
    elif args.cmd == "quality":
        return run_quality()
    return 0


if __name__ == "__main__":
    sys.exit(main())
