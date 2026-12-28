"""Build the Week 3 DuckDB clean tables from the supplied source files."""

from __future__ import annotations

from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
SQL_FILE = Path(__file__).resolve().parent / "sql" / "clean_tables.sql"
DATABASE = Path(__file__).resolve().parent / "analytics" / "harvestiq_week3.duckdb"


def main() -> None:
    DATABASE.parent.mkdir(parents=True, exist_ok=True)
    connection = duckdb.connect(str(DATABASE))
    try:
        connection.execute(SQL_FILE.read_text(encoding="utf-8"))
        checks = {
            "clean_transactions": connection.execute("SELECT count(*) FROM clean_transactions").fetchone()[0],
            "market_prices_daily": connection.execute("SELECT count(*) FROM market_prices_daily").fetchone()[0],
            "kolar_missing_dates": connection.execute(
                """
                SELECT count(*)
                FROM generate_series(DATE '2025-12-01', DATE '2026-11-30', INTERVAL 1 DAY) d(day)
                LEFT JOIN market_prices_daily m ON m.market_date = d.day
                WHERE m.market_date IS NULL
                """
            ).fetchone()[0],
        }
        if checks["market_prices_daily"] != 365 or checks["kolar_missing_dates"] != 0:
            raise RuntimeError(f"Kolar market coverage check failed: {checks}")
        print(f"Built {DATABASE}")
        print(checks)
    finally:
        connection.close()


if __name__ == "__main__":
    main()
