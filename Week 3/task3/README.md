# Task 3 — DuckDB clean tables and documented measures

The Task 3 implementation is complete. The canonical implementation files are:

- [`clean_tables.sql`](clean_tables.sql) — documented SQL definitions and table builds.
- [`build_duckdb.py`](build_duckdb.py) — reproducible DuckDB build command.
- [`harvestiq_week3.duckdb`](harvestiq_week3.duckdb) — generated DuckDB database.

Run from the repository root:

```bash
.venv/bin/python "Week 3/task3/build_duckdb.py"
```

Verified outputs:

- `clean_transactions`: 6,173 rows
- `market_prices_daily`: 365 Kolar APMC rows
- Kolar missing dates: 0
- Measures defined once in SQL: payment delay, price gap, quantity conversion, rejected quantity and accepted quantity
- Original source files remain read-only inputs
