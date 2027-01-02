# HarvestIQ – Task 4: BRD Measure Results

## 1. Purpose

Task 4 prepares and validates result tables for the 10 business measures defined in the HarvestIQ Business Requirements Document (BRD).

## 2. Files

| File | Purpose |
|---|---|
| `task4_measure_checklist.md` | BRD measure mapping, input requirements, validation results and limitations |
| `task4_measure_results.sql` | SQL script used to create the 10 result tables |
| `check_transaction_matching.py` | Supporting raw-to-clean transaction matching checks |

## 3. Output Database

Database: `harvestiq_task4_results.duckdb`

The output database is stored in the main `HarvestIQ_Work` project folder, separate from the source databases.

## 4. Result Tables

The SQL script creates 10 result tables:

1. `gross_quantity_result`
2. `rejected_quantity_result`
3. `saleable_quantity_result`
4. `rejection_rate_result`
5. `payment_delay_result`
6. `price_gap_result`
7. `freight_per_saleable_kg_result`
8. `rejection_adjusted_margin_result`
9. `brand_standardisation_result`
10. `mixed_grade_truck_allocation_result`

## 5. Measure Validation Summary

- Nine result tables contain 6,173 rows each.
- The price gap result contains 162 Direct-MT records.
- All 10 result tables were checked for row counts and available calculated values.
- Gross quantity in kilograms is available for 1,865 records.
- The remaining 4,308 crate records require a confirmed crate weight.
- Other measures remain pending where required business inputs or client confirmations are unavailable.

## 6. Transaction Matching Validation

The supporting Python script compared the raw and clean transaction databases using read-only connections.

| Validation check | Result |
|---|---:|
| Raw rows | 6,173 |
| Clean rows | 6,173 |
| Matched transaction keys | 6,111 |
| Keys with different counts | 0 |
| Duplicate groups | 62 |
| Matching detail groups | 4,856 |
| Groups with different counts | 0 |

### Findings

- Raw and clean databases contain the same total number of rows.
- No differences in transaction-key counts were detected.
- All 62 duplicate groups were retained in both databases.
- Duplicate records were identified but not deleted.
- The script completed successfully using read-only database connections.

## 7. Important Limitations

- Rejection calculations require confirmation of the correct rejection basis.
- Saleable quantity depends on confirmed rejected quantity.
- Payment delay requires a due date.
- Modern Trade price comparison requires compatible units and categories. The 162 Direct-MT records include 41 Dispatch records, which must not automatically be treated as sales.
- Freight cost is unavailable.
- Required financial inputs for margin calculation are unavailable or unconfirmed.
- Raw brand information is unavailable.
- Purchase-to-truck linkage is unavailable.

No missing business values have been invented or replaced with zero.

## 8. Validation Reference

Refer to `task4_measure_checklist.md` for detailed measure definitions, input requirements, SQL mapping, row counts and limitations.