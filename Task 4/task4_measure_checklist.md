# HarvestIQ – Task 4: BRD Measure Checklist

## 1. Purpose and source

This checklist maps the 10 BRD measures to the available data, records the Task 4 result tables, and documents data-quality exceptions and missing business inputs.

- Clean source database: `harvestiq_week3.duckdb`
- Raw source database: `HarvestIQ_Raw.duckdb`
- Existing source SQL: `clean_tables.sql`
- Task 4 SQL: `task4_measure_results.sql`
- Task 4 results database: `harvestiq_task4_results.duckdb`

The source databases were not modified for Task 4. Result tables are stored separately. Missing business inputs were not replaced with assumed values.

## 2. BRD measure checklist and Task 4 results

| No. | BRD measure | BRD section | Main required inputs | Task 4 result table | Rows | Calculated / available | Current status |
|---:|---|---|---|---|---:|---:|---|
| 1 | Gross Quantity (kg) | 7.2, 10.1 | Quantity, unit, confirmed crate weight | `gross_quantity_result` | 6,173 | 1,865 kg values | 4,308 crate records await crate weight |
| 2 | Rejected Quantity (kg) | 7.1, 7.2 | Gross quantity, rejection value/type, approved basis | `rejected_quantity_result` | 6,173 | 0 | Pending rejection-basis confirmation |
| 3 | Saleable Quantity (kg) | 7.2, 10.1 | Gross and rejected quantity | `saleable_quantity_result` | 6,173 | 0 | Pending confirmed gross and rejected quantities |
| 4 | Rejection Rate (%) | 10.1, 10.3 | Rejected quantity, received quantity | `rejection_rate_result` | 6,173 | 0 | Pending input/basis confirmation |
| 5 | Payment Delay (Days) | 7.9, 10.7 | Due date, payment date | `payment_delay_result` | 6,173 | 0 | Due date unavailable |
| 6 | Price Gap (Rs./Quintal) | 7.7, 10.5 | Modern Trade price, Kolar APMC maximum price, compatible date/category/unit | `price_gap_result` | 162 | 0 | Date matched; unit and category compatibility pending |
| 7 | Freight per Saleable kg | 10.3 | Freight cost, saleable quantity | `freight_per_saleable_kg_result` | 6,173 | 0 | Freight cost unavailable |
| 8 | Rejection-Adjusted Margin per Saleable kg | 7.3, 10.1 | Sales proceeds, procurement cost, freight, other approved costs, saleable quantity | `rejection_adjusted_margin_result` | 6,173 | 0 | Required financial inputs unavailable/unconfirmed |
| 9 | Brand Standardisation | 7.4 | Raw brand | `brand_standardisation_result` | 6,173 | 0 | Raw brand field unavailable |
| 10 | Mixed-Grade Truck Allocation | 7.5, 10.6 | Date, collection point, grade, purchase quantity, truck quantity | `mixed_grade_truck_allocation_result` | 6,173 | 0 | Purchase-to-truck linkage and truck quantity unavailable |

**Important distinction:** The existing `monthly_measures` and `transaction_market_measures` tables contain earlier calculations. Some earlier calculations use formulas that do not meet the BRD definition. The Task 4 result tables above are separate outputs and deliberately leave values uncalculated where the required basis or inputs are not confirmed. For example, the earlier clean table calculated rejected and accepted quantities for some rows using the existing percentage formula; Task 4 does not treat those as approved BRD results until the rejection basis is confirmed.

## 3. Source database and data-quality checks

### 3.1 Database structure and coverage

The clean database contains these tables: `measure_definitions`, `clean_transactions`, `market_prices_daily`, `transaction_market_measures`, and `monthly_measures`.

| Check | Finding |
|---|---|
| Clean transaction rows | 6,173 |
| Transaction date range | 2025-12-01 to 2026-11-30 |
| Valid transaction dates | 6,173; none missing |
| Source file and source row references | Available for all 6,173 rows |
| Distinct source files | 12 |
| Existing monthly measure rows | 132 |
| Existing transaction-market measure rows | 6,173 |
| Existing measure definitions | 5 |
| Existing `raw_transactions` view | Not retrieved because its expected CSV source path was unavailable |

### 3.2 Existing calculations that need caution

- `gross_quantity_kg`: Kg and Qtl conversions exist; Crates remain unconverted because crate weight is not confirmed.
- `rejected_quantity_kg`: the existing clean-table formula uses gross kg × rejection percentage / 100. It does not implement the future crate-count interpretation rule and its quantity basis requires confirmation.
- `accepted_quantity_kg`: existing formula is gross quantity minus rejected quantity; it inherits missing-input and rejection-basis limitations.
- `payment_delay_days`: existing formula uses payment date minus transaction date. The BRD requires payment date minus due date.
- `price_gap_rs_per_quintal`: existing formula uses Kolar modal price. The BRD Modern Trade comparison requires Kolar APMC maximum price.

Existing monthly-measure coverage: 132 rows; market populated for 120 (12 missing); gross quantity for 130 (2 missing); rejected and accepted quantity for 128 each (4 missing each); gross amount for 132; average payment delay for 132; average price gap for 9 (123 missing). These are existing table values, not proof that each calculation follows the BRD.

Existing transaction-market coverage: Kolar market date, min/modal/max prices and arrivals populated for 142 of 6,173 rows; missing for 6,031. Existing price gaps populated for 15 rows. The existing join uses Kolar market name and transaction date and the existing gap uses modal price.

### 3.3 Transaction quality and references

- Duplicate review: 6,173 clean rows, 6,111 distinct transaction IDs and 62 duplicate groups using transaction ID plus source file. Duplicates were not deleted. Some inspected groups had different quantities; further review is required.
- Transaction and invoice linkage: `TXN_NO` is available, but a separate invoice reference and purchase-to-sales linkage are not established.
- Quantity and amount: no zero or negative original quantities or amounts were found.
- `AMOUNT` exists for all 6,173 rows. Its business meaning by transaction type is not confirmed, so it cannot automatically be treated as confirmed sales proceeds or procurement cost.
- Transaction types are Buy (1,702), PUR (1,704), Purchase (1,683), Dispatch (332), SALE (393), and Sale (359). Their business meanings must be confirmed before categories are combined.
- Transaction rates are populated for all 6,173 rows and are positive. Rate units and calculation basis need confirmation before cross-unit comparison.
- Party names, variety and grade are populated for all 6,173 rows. Party code is missing for 261; market is missing for 1,275.
- Quantity units: Crates 4,308; Kg 1,248; Qtl 617. Qtl can be converted at 100 kg per quintal; crate conversion needs confirmed crate weight.

### 3.4 Rejection data

- `REJECT_PCT` is missing for 1,553 of 6,173 rows; 4,620 values are present.
- Available values range from 0 to 10; none is above 15. The current values are percentage-style under the BRD threshold rule.
- Raw values include text/symbol formats such as `8 pct` and `5%`; cleaning normalised these while retaining the numeric values. Missing values remained missing.
- The remark `rejected 2 crates` occurs in 801 records across Crates, Kg and Qtl transaction units. The remark does not prove whether those crates are already represented in `REJECT_PCT`.
- Crate weight and the correct rejection quantity basis require client confirmation.

### 3.5 Payment dates

Payment dates are available for 5,735 rows and missing for 438. In 59 records, payment date is earlier than transaction date. Due date and invoice date are unavailable. The BRD payment-delay formula therefore cannot be calculated from the supplied fields.

### 3.6 Kolar APMC market data and Modern Trade comparison

- `market_prices_daily` contains 365 Kolar APMC tomato records for 2025-12-01 to 2026-11-30, with 365 unique dates and no missing dates.
- All 365 records have source name, source record reference, download date, arrivals and min/modal/max prices. Arrivals use Metric Tonnes; price unit is Rs./Quintal.
- All 365 maximum prices are positive and populated. Minimum ≤ modal ≤ maximum holds for all 365 records.
- There are 162 Direct-MT records in the Task 4 price-gap result. These comprise 121 SALE/Sale records and 41 Dispatch records. The 121 sale records have dates matched to Kolar dates; Dispatch records must not automatically be treated as sale-price observations.
- The Modern Trade records use Crates (87), Kg (20) and Qtl (14) among the 121 SALE/Sale records. The transaction-rate unit/basis is not confirmed.
- Modern Trade variety/grade labels do not have an approved mapping to Kolar market categories (`Tomato` and `Hybrid`). Date matching alone does not establish a valid price comparison.
- The BRD formula is Modern Trade price minus Kolar APMC maximum price; percentage gap is the price difference divided by Kolar APMC maximum price × 100. No differences were calculated because unit and category compatibility remain unconfirmed. Do not substitute modal price.

### 3.7 Freight, margin and brand inputs

- No dedicated freight-cost field was found in raw or clean transactions; no freight-related remarks were identified.
- Sales proceeds, procurement cost, freight and other approved attributable costs are not separately confirmed. `AMOUNT` meaning by transaction type requires client confirmation.
- No raw brand or standardised brand field exists. `VARIETY` and `GRADE` are not confirmed brand fields; remarks do not provide brand information. Do not map all values to `Hybrid` without source data or client confirmation.

### 3.8 Truck and collection-point inputs

- Truck numbers are present for 541 rows; 5,632 rows have no truck number. Only two distinct masked truck-number formats occur, and they may represent the same masked registration; they are not reliable unique trip identifiers.
- All 541 truck-number records belong to Dispatch, SALE and Sale transactions; none belong to Buy, PUR or Purchase.
- All 541 truck-number records have dates, grades and quantities, but quantities use Crates, Kg and Qtl. Truck quantity is not confirmed as truck capacity.
- Purchase records total 5,089. Three named collection points are present in 3,814 purchase records: Srinivaspur point (1,307), Kolar yard (1,287) and Mulbagal point (1,220); 1,275 market values are missing.
- The `MARKET` field mixes collection points, markets and sales destinations. Truck market-to-purchase collection-point mapping is unconfirmed. Exact date/market/grade matching found no matches in the validation performed.
- Grade labels include 12 variants, including First/1st and Second/2nd; standardisation requires confirmation.
- Purchase-to-truck linkage, total truck quantity and approved grade allocation basis are unavailable. No grade shares or truck allocations have been calculated.

## 4. Task 4 result-table validation

All 10 result tables were found in `harvestiq_task4_results.duckdb`. Their row counts and measure-column availability were checked.

| Result table | Rows | Measure values available | Missing / pending | Main status |
|---|---:|---:|---:|---|
| `gross_quantity_result` | 6,173 | 1,865 | 4,308 | Crate weight pending |
| `rejected_quantity_result` | 6,173 | 0 | 6,173 | Rejection basis pending |
| `saleable_quantity_result` | 6,173 | 0 | 6,173 | Depends on gross and rejected quantity |
| `rejection_rate_result` | 6,173 | 0 | 6,173 | Required inputs/basis pending |
| `payment_delay_result` | 6,173 | 0 | 6,173 | Due date unavailable; 5,735 payment dates present, 438 missing |
| `price_gap_result` | 162 | 0 absolute / 0 percentage | 162 | Unit and category compatibility pending |
| `freight_per_saleable_kg_result` | 6,173 | 0 | 6,173 | Freight cost unavailable |
| `rejection_adjusted_margin_result` | 6,173 | 0 | 6,173 | Required financial inputs unavailable/unconfirmed |
| `brand_standardisation_result` | 6,173 | 0 | 6,173 | Raw brand unavailable |
| `mixed_grade_truck_allocation_result` | 6,173 | 0 | 6,173 | Purchase-to-truck linkage and total truck quantity unavailable |

The result tables retain rows and use calculation-status fields to explain why a measure is unavailable. A zero count of calculated values means the measure was not calculated; it does not mean the business value is zero.

## 5. Known limitations and required client clarifications

1. Confirm crate weight and quantity conversion rules.
2. Confirm rejection interpretation and the correct received-quantity basis; clarify how crate rejection remarks relate to `REJECT_PCT`.
3. Provide or identify due date/invoice date for payment delay.
4. Provide freight cost and an approved freight allocation method.
5. Define `AMOUNT` by transaction type and identify sales proceeds, procurement cost and other approved costs.
6. Confirm Modern Trade transaction-rate basis, compatible price units, and variety/grade mapping to Kolar APMC categories. Keep Dispatch separate from sale observations.
7. Provide raw brand data or an approved mapping source.
8. Confirm collection-point mapping, truck trip/capacity fields, purchase-to-truck linkage, and grade standardisation.
9. Review duplicate transaction groups and confirm whether they are repeated entries or valid separate transactions.

Missing values must remain identified as missing or pending. Do not assume crate weight, due dates, freight, costs, brand mappings, category mappings or truck capacity.

## 6. Validation rules

1. Each BRD measure must have a definition, required inputs, result table and SQL mapping.
2. Confirm required source columns and check result-table row counts.
3. Check measure columns for available and missing values; explain pending values with calculation statuses.
4. Use approved BRD formulas and compatible units/categories.
5. Use weighted calculations for aggregated per-kg measures where applicable.
6. Preserve source records and traceability; do not delete duplicates without approval.
7. Do not replace missing business inputs with assumed values.

## 7. Measure-to-SQL mapping and output database

All 10 result tables are created by `task4_measure_results.sql` and stored in `harvestiq_task4_results.duckdb`.

| No. | BRD measure | Result table | SQL file |
|---:|---|---|---|
| 1 | Gross Quantity (kg) | `gross_quantity_result` | `task4_measure_results.sql` |
| 2 | Rejected Quantity (kg) | `rejected_quantity_result` | `task4_measure_results.sql` |
| 3 | Saleable Quantity (kg) | `saleable_quantity_result` | `task4_measure_results.sql` |
| 4 | Rejection Rate (%) | `rejection_rate_result` | `task4_measure_results.sql` |
| 5 | Payment Delay (Days) | `payment_delay_result` | `task4_measure_results.sql` |
| 6 | Price Gap (Rs./Quintal) | `price_gap_result` | `task4_measure_results.sql` |
| 7 | Freight per Saleable kg | `freight_per_saleable_kg_result` | `task4_measure_results.sql` |
| 8 | Rejection-Adjusted Margin per Saleable kg | `rejection_adjusted_margin_result` | `task4_measure_results.sql` |
| 9 | Brand Standardisation | `brand_standardisation_result` | `task4_measure_results.sql` |
| 10 | Mixed-Grade Truck Allocation | `mixed_grade_truck_allocation_result` | `task4_measure_results.sql` |

- Results database: `harvestiq_task4_results.duckdb`
- Clean source: `harvestiq_week3.duckdb` (read-only)
- Raw source: `HarvestIQ_Raw.duckdb` (read-only)
- Source tables were kept separate from Task 4 result tables.
- Unavailable calculations are marked with explicit statuses; no missing business values were assumed.
