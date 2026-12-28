# Week 3 DuckDB clean tables

Run from the repository root:

```bash
.venv/bin/python "Week 3/build_duckdb.py"
```

The build reads the original client CSVs and the already-preserved Kolar/Chintamani public extract. It writes only `Week 3/analytics/harvestiq_week3.duckdb`; source CSVs are never overwritten.

## Tables

- `measure_definitions`: one registry of formulas and assumptions.
- `clean_transactions`: standardized transaction dates, quantities, rejection quantities, accepted quantities and payment delay.
- `market_prices_daily`: Kolar APMC Tomato public prices and arrivals only.
- `transaction_market_measures`: transaction rows joined to Kolar daily market data and the single price-gap definition.
- `monthly_measures`: monthly aggregations that reuse the fields above instead of redefining measures.

## Measure definitions

- `payment_delay_days`: `payment_date - transaction_date`; `NULL` when either date is missing or invalid.
- `price_gap_rs_per_quintal`: `transaction_rate - kolar_modal_price`; calculated only when the client quantity unit is `Qtl`, because the public modal price is reported per quintal. Other unit conversions are not guessed.
- `gross_quantity_kg`: `QTY` for `Kg`, `QTY * 100` for `Qtl`, and `NULL` for `Crates` because no crate conversion was supplied.
- `rejected_quantity_kg`: `gross_quantity_kg * rejected_pct / 100` when both inputs are available.
- `accepted_quantity_kg`: `gross_quantity_kg - rejected_quantity_kg` when both inputs are available.

Freight and margin are not calculated because the supplied transaction schema has no freight field and the design marks the final cost basis for client confirmation.
