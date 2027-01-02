# HarvestIQ – Phase 1 Design Document

**Project:** HarvestIQ – Data Foundation and Market Analytics  
**Client:** Kolar Fresh Agro Aggregators  
**Release:** v1.0.0  
**Phase:** Phase 1 – Data Foundation and Market Analytics  
**Document Status:** Draft – Pending Client Approval  
**Prepared by:** HarvestIQ Engineering Team  
**Document Version:** 1.0  
**Last Updated:** 16 December 2026

---

# 1. Purpose and Scope

## 1.1 Purpose

The purpose of HarvestIQ Phase 1 is to establish one reliable, validated and traceable picture of the client's historical business performance over the previous twelve months and compare it with actual agricultural market conditions.

The primary business question is:

**How much does the business actually earn per kilogram after accounting for rejection and freight costs?**

The system will organize historical transaction records, validate the underlying data, standardize quantities, incorporate public market-price information and produce documented business measures.

The resulting platform will help the client understand:

- Actual realized revenue and margins.
- Profitability by buyer and month.
- The impact of rejected produce on business performance.
- Freight expenses and their impact on margins.
- Payment delays and outstanding payment patterns.
- Differences between the client's transaction prices and Kolar APMC market prices.
- Data completeness, accuracy and reliability.

## 1.2 Phase 1 Objectives

The following objectives define the scope of this release:

1. Load and reconcile all twelve monthly client transaction files.
2. Preserve original source records and maintain traceability.
3. Validate every available column against documented rules.
4. Identify duplicate records, test records and invalid records.
5. Standardize quantity units to support consistent comparisons.
6. Collect daily tomato prices and arrivals for Kolar APMC from the specified public market-data source.
7. Preserve public market data without manually editing source values.
8. Develop documented SQL-based business measures.
9. Build a dashboard for historical business and market analytics.
10. Prepare a findings report of no more than six pages.
11. Produce a separate data-quality note.
12. Provide a reproducible environment and one-command rebuild process.

## 1.3 Scope Boundaries

### Included in Phase 1

- Historical transaction-data ingestion.
- Data validation and cleaning.
- Duplicate and test-record isolation.
- Quantity-unit standardization.
- Market-data collection and integration.
- Analytical data modelling.
- SQL-based measures.
- Streamlit dashboard.
- Findings report.
- Data-quality documentation.
- Automated validation and reproducible builds.

### Excluded from Phase 1

- Forecasting and predictive analytics.
- Future market-price predictions.
- Automated purchasing recommendations.
- Automated selling or trading decisions.
- Production financial or accounting integrations not specified in the brief.

Forecasting is reserved for a future release (Release 2.0).

---

# 2. Data Flow

## 2.1 High-Level Data Flow

- **Input files:** Twelve monthly client transaction files covering the previous twelve months, along with daily tomato prices and arrivals for Kolar APMC obtained from Agmarknet/data.gov.in.
- **Cleaning steps:** Preserve and inventory source records, validate every column, identify duplicates and test rows, standardize quantity units, document invalid and missing values, and record market-data source, download date and missing days.
- **Output tables:** Validated and standardized client transaction tables, rejection and exception records, daily Kolar market-data tables, and analytical tables containing buyer/month profitability and market comparisons.

## 2.2 Data Pipeline Architecture

The proposed pipeline follows these stages:

**Stage 1 – Source Data Collection**

Collect the twelve monthly client transaction files and the corresponding public Kolar APMC market-data records.

Each source file must be registered in a file inventory before processing.

**Stage 2 – Raw Data Ingestion**

Load source records into a raw-data layer.

The original records must remain available for auditing and comparison.

No original source file should be overwritten during cleaning.

**Stage 3 – Data Validation**

Validate:

- Column availability.
- Data types.
- Missing values.
- Duplicate records.
- Invalid dates.
- Invalid numerical values.
- Quantity units.
- Unexpected categorical values.
- Test or sample records.

**Stage 4 – Data Cleaning and Standardization**

Apply documented transformations to prepare the records for analysis.

Examples include:

- Standardizing date formats.
- Standardizing quantity units.
- Normalizing text fields.
- Handling missing values according to documented rules.
- Separating invalid, duplicate and test records.
- Maintaining original values alongside standardized values where necessary.

**Stage 5 – Market Data Integration**

Import the corresponding daily tomato prices and arrivals for Kolar APMC.

Preserve source values and maintain metadata identifying the source and download date.

Missing market-data days must be documented.

**Stage 6 – Analytical Data Modelling**

Prepare structured tables for transaction analysis, market comparisons and business measures.

**Stage 7 – Reporting and Visualization**

Use documented SQL queries and analytical outputs to generate:

- Buyer-wise analysis.
- Monthly performance analysis.
- Rejection analysis.
- Freight analysis.
- Payment-delay analysis.
- Kolar APMC market-price comparisons.

**Stage 8 – Quality Assurance and Delivery**

Run automated checks, generate data-quality documentation and prepare the dashboard and findings report.

---

# 3. Proposed Technology Architecture

The following technology stack follows the Phase 1 starter-kit requirements.

| Component | Technology | Purpose |
|---|---|---|
| Programming language | Python 3.11+ | Data processing and pipeline development |
| Analytical database | DuckDB | SQL-based analytical processing |
| Storage format | Parquet | Efficient structured data storage |
| Data processing | Polars or pandas | Data transformation and analysis |
| Data validation | Pandera or Great Expectations | Schema and data-quality validation |
| Dashboard | Streamlit | Interactive analytics |
| API framework | FastAPI | Backend/API support where required |
| Environment | Docker | Reproducible execution |
| Version control | GitHub | Collaboration and source control |
| CI/CD | GitHub Actions | Automated checks and validation |
| Workflow orchestration | Prefect | Pipeline execution and monitoring |

The final choice between Polars and pandas, and between Pandera and Great Expectations, should be documented by the engineering team before implementation.

## 3.1 Architectural Principles

1. **Traceability:** Every analytical result should be traceable to its underlying source records.
2. **Reproducibility:** The same source files and configuration should produce consistent outputs.
3. **Data preservation:** Original source data must not be silently modified or discarded.
4. **Validation first:** Invalid records should be identified before analytical calculations.
5. **Separation of concerns:** Ingestion, validation, transformation, analytics and presentation should remain separate.
6. **Documentation:** Every important transformation and business calculation must be documented.
7. **Privacy:** Personal data should not be collected or exposed in analytical outputs.

---

# 4. Proposed Data Model and Tables

The proposed data model separates source data, validated data, public market data and analytical outputs.

Exact source column names and financial fields must be confirmed against the twelve client files before finalizing the schema.

## 4.1 Source File Registry – `source_file_registry`

**Purpose:** Maintain an inventory of all input files and track their processing status.

| Column | Description |
|---|---|
| file_id | Unique identifier for the source file |
| file_name | Original file name |
| file_type | Client transaction or market-data file |
| reporting_period | Month/year represented by the file |
| source_name | Original data source |
| received_at | Date the file was received |
| file_hash | File fingerprint for identifying changes |
| record_count | Number of records loaded |
| processing_status | Pending, processed or failed |
| processed_at | Date and time of processing |

This table provides a record of which files were processed and whether all twelve monthly files have been accounted for.

## 4.2 Raw Transaction Table – `raw_transactions`

**Purpose:** Preserve transaction records as received from the client.

Proposed fields:

| Column | Description |
|---|---|
| raw_record_id | Internal unique record identifier |
| file_id | Reference to source file |
| source_row_number | Original row position |
| transaction_date | Transaction date |
| farmer_code | Farmer reference, if available |
| buyer | Buyer name or identifier |
| commodity | Agricultural commodity |
| quantity | Original quantity |
| quantity_unit | Original unit |
| rate | Recorded transaction rate |
| gross_amount | Recorded gross amount, if available |
| rejection_quantity | Recorded rejected quantity, if available |
| rejection_amount | Recorded rejection value, if available |
| freight_amount | Recorded freight amount, if available |
| payment_date | Actual payment date, if available |
| payment_status | Payment status, if available |
| original_values | Preserved source values where needed |

The final columns must be mapped to the actual client-file structure.

## 4.3 Clean Transaction Table – `clean_transactions`

**Purpose:** Store validated and standardized transactions for analytical processing.

Proposed fields:

| Column | Description |
|---|---|
| transaction_id | Unique transaction identifier |
| source_file_id | Original source-file reference |
| source_row_number | Original row reference |
| transaction_date | Standardized transaction date |
| farmer_code | Farmer reference, if available |
| buyer_id | Standardized buyer reference |
| commodity | Standardized commodity |
| gross_quantity_kg | Gross quantity converted to kilograms |
| rejected_quantity_kg | Rejected quantity converted to kilograms |
| accepted_quantity_kg | Accepted quantity in kilograms, where derivable |
| transaction_rate | Recorded transaction rate |
| gross_amount | Gross transaction amount |
| rejection_amount | Rejection-related amount, if available |
| freight_amount | Freight cost |
| payment_date | Payment date, if available |
| payment_status | Payment status, if available |
| validation_status | Validation outcome |

The relationship between gross quantity, rejected quantity and accepted quantity must be validated against the actual business records.

## 4.4 Rejected and Exception Records – `rejected_records`

**Purpose:** Keep records that cannot safely enter the clean analytical dataset.

Proposed fields:

| Column | Description |
|---|---|
| exception_id | Unique exception identifier |
| source_file_id | Original source file |
| source_row_number | Original source row |
| record_reference | Original record identifier, if available |
| exception_type | Duplicate, test, invalid or incomplete |
| exception_reason | Explanation of the issue |
| affected_column | Column responsible for the issue |
| detected_at | Date of detection |
| resolution_status | Pending, resolved or excluded |
| resolution_note | Explanation of resolution |

Invalid records must not be silently deleted.

Duplicate and test records must be isolated with documented reasons.

## 4.5 Market Data Table – `market_prices_daily`

**Purpose:** Store daily public market-price and arrival information for Kolar APMC.

Proposed fields:

| Column | Description |
|---|---|
| market_record_id | Unique market-data record identifier |
| market_date | Date of market observation |
| market_name | Kolar APMC |
| commodity | Tomato |
| variety | Variety, if supplied |
| min_price | Minimum reported market price |
| max_price | Maximum reported market price |
| modal_price | Modal market price |
| arrivals | Reported market arrivals |
| arrival_unit | Original arrival unit |
| price_unit | Original price unit |
| source_name | Agmarknet/data.gov.in |
| source_download_date | Date of download |
| source_record_reference | Original source reference |

Market values must be preserved as reported.

Any unit conversion required for comparison must be performed in a separate derived field or analytical view, with the conversion documented.

Missing market-data dates must be recorded rather than silently filled.

## 4.6 Buyer Dimension – `dim_buyer`

**Purpose:** Maintain consistent buyer references for analysis.

| Column | Description |
|---|---|
| buyer_id | Unique buyer identifier |
| buyer_name | Standardized buyer name |
| original_buyer_name | Original name from source |
| active_status | Whether the buyer appears in the reporting period |

Buyer-name standardization must not combine different buyers merely because their names look similar.

## 4.7 Analytical Output Tables

The following analytical outputs are proposed.

### A. `buyer_monthly_performance`

Contains:

- Reporting month.
- Buyer.
- Gross quantity.
- Rejected quantity.
- Accepted quantity.
- Gross transaction value.
- Rejection value, where available.
- Freight cost.
- Realized revenue, subject to the approved accounting definition.
- Margin per kilogram, subject to approved cost definitions.

### B. `rejection_analysis`

Contains:

- Reporting month.
- Buyer.
- Total gross quantity.
- Total rejected quantity.
- Rejection percentage.
- Rejection-related financial impact, where supported by source records.

### C. `freight_analysis`

Contains:

- Reporting month.
- Buyer.
- Total freight cost.
- Freight cost per kilogram.
- Freight cost as a percentage of the relevant revenue base, where meaningful.

### D. `payment_analysis`

Contains:

- Reporting month.
- Buyer.
- Number of transactions.
- Payment dates.
- Payment delays.
- Outstanding amounts, where available.

### E. `market_comparison`

Contains:

- Reporting date/month.
- Kolar APMC market prices.
- Client transaction prices.
- Price differences.
- Market-data availability.
- Relevant quantity and unit information.

---

# 5. Relationships Between Tables

The proposed relationships are:

- `source_file_registry` → `raw_transactions`: One source file can contain multiple transaction records.
- `raw_transactions` → `clean_transactions`: Each accepted clean record must retain a reference to its source record.
- `raw_transactions` → `rejected_records`: A source record may be associated with a documented exception.
- `dim_buyer` → `clean_transactions`: Buyer identifiers connect transactions to standardized buyer references.
- `clean_transactions` → `buyer_monthly_performance`: Validated transactions contribute to monthly buyer-level measures.
- `market_prices_daily` → `market_comparison`: Public market records provide the comparison benchmark.

Relationships must be implemented using stable identifiers wherever available.

Farmer codes may be used for reconciliation where appropriate, but farmer personal information must not be exposed in the analytical dashboard.

---

# 6. Business Measures and Calculation Definitions

This section is particularly important because the main client question concerns actual earnings per kilogram after rejection.

Every measure must have a documented definition, calculation method, unit and source fields.

Financial definitions marked for client confirmation must not be treated as finalized until approved.

## 6.1 Gross Quantity

Total quantity recorded before rejection.

**Proposed calculation:**

Gross Quantity (kg) = Sum of standardized gross transaction quantities.

Unit: kilograms.

## 6.2 Rejected Quantity

Total quantity rejected during the relevant transaction or reporting period.

Rejected Quantity (kg) = Sum of standardized rejected quantities.

Unit: kilograms.

## 6.3 Accepted Quantity

Quantity remaining after rejection.

Accepted Quantity (kg) = Gross Quantity (kg) − Rejected Quantity (kg).

This calculation is valid only where both quantities represent the same transaction and compatible measurement basis.

## 6.4 Rejection Percentage

Measures the proportion of gross produce that was rejected.

Rejection Percentage = (Rejected Quantity / Gross Quantity) × 100.

Unit: percentage.

A zero gross quantity must not produce a division-by-zero error.

## 6.5 Gross Transaction Value

Total transaction value recorded before applicable deductions.

The calculation must follow the client's recorded amount or approved pricing basis.

## 6.6 Freight Cost

Total transportation or freight expense associated with the relevant transaction.

Freight Cost = Sum of applicable recorded freight amounts.

Freight cost should be available at transaction, buyer and monthly levels where the source data supports it.

## 6.7 Freight Cost per Kilogram

Freight Cost per kg = Total Freight Cost / Relevant Quantity in kg.

The denominator must be confirmed with the client. Gross quantity and accepted quantity can produce different interpretations.

## 6.8 Realized Revenue

The amount actually realized from transactions after accounting for the applicable commercial adjustments.

The treatment of rejection deductions, discounts, returns and other adjustments must be confirmed against the client's records.

## 6.9 Margin per Kilogram

This is the primary business measure.

The proposed calculation framework is:

**Margin per kg = (Approved realized revenue − applicable costs) / approved quantity basis.**

The client must confirm:

- Which costs should be included.
- Whether freight is deducted separately.
- How rejected produce is financially valued.
- Whether the denominator is gross quantity or accepted quantity.
- How discounts, commissions and other deductions are treated.
- Whether the measure represents gross contribution or another accounting definition.

The dashboard must clearly label the approved calculation so that investors do not confuse revenue per kilogram with actual margin per kilogram.

## 6.10 Buyer-wise Margin

Aggregate the approved margin calculation for each buyer.

The output should support comparisons between buyers and identify differences in rejection, freight and other applicable costs.

## 6.11 Monthly Margin

Aggregate the approved business measures by reporting month.

This enables the client to understand changes in business performance over the twelve-month period.

## 6.12 Payment Delay

Where transaction and payment dates are available:

Payment Delay (days) = Actual Payment Date − Relevant Transaction or Due Date.

The client must confirm whether the correct reference date is the transaction date, invoice date or contractual due date.

Missing payment dates must be identified rather than interpreted as zero-day delays.

## 6.13 Market Price Difference

Market Price Difference = Client Transaction Price − Kolar APMC Reference Price.

The client transaction price and market reference must use comparable units, dates and price definitions.

A positive difference means the client transaction price is higher than the selected reference price; a negative difference means it is lower.

The market reference price must be approved, including whether modal price is the appropriate benchmark.

---

# 7. Data Quality and Validation Checks

Data validation is mandatory before records enter the clean analytical layer.

## 7.1 File-Level Checks

- Confirm that all twelve monthly client files have been received.
- Verify file readability.
- Record original filenames.
- Record file hashes.
- Record reporting periods.
- Check whether any monthly file is missing.
- Check whether a file has been processed more than once.
- Record the number of rows loaded from each file.

## 7.2 Schema Validation

- Validate every available source column.
- Verify expected data types.
- Identify missing required columns.
- Identify unexpected columns.
- Check whether column names or formats change between monthly files.
- Document all source-to-target field mappings.

## 7.3 Transaction Validation

- Identify missing transaction dates.
- Identify invalid date formats.
- Check missing buyer references where required.
- Check missing quantity values.
- Identify zero or negative quantities for investigation.
- Identify invalid or negative monetary values.
- Validate quantity units.
- Identify records with inconsistent transaction values.
- Check accepted quantity calculations where source fields permit.
- Identify duplicate transaction records.
- Identify test and sample records.

## 7.4 Duplicate Detection

Duplicate detection should consider available business identifiers and transaction attributes.

Potential matching fields include:

- Transaction reference.
- Transaction date.
- Farmer code.
- Buyer.
- Quantity.
- Amount.

A matching combination is an investigation signal, not automatic proof of duplication.

Duplicate records must be isolated and documented.

## 7.5 Quantity Validation

- Convert supported quantity units into kilograms.
- Preserve original quantity and original unit.
- Record the conversion rule.
- Check that gross and rejected quantities use compatible units.
- Investigate negative or implausible values.
- Verify that rejected quantity does not exceed gross quantity where the business definition requires this relationship.

## 7.6 Market Data Validation

- Verify the selected market is Kolar APMC.
- Verify the commodity is tomato.
- Verify the reporting period matches the twelve-month client period.
- Record market-data source.
- Record download date.
- Preserve the original reported price and arrival values.
- Validate price and arrival units.
- Identify missing market-data dates.
- Identify duplicate market observations.
- Document any changes in source format.

Public market data must not be manually edited to make it match client transaction records.

## 7.7 Analytical Validation

- Reconcile clean and exception record counts with the raw input.
- Verify quantity aggregations.
- Verify monetary aggregations.
- Check for division-by-zero errors.
- Check missing values in analytical outputs.
- Verify buyer-level totals against transaction-level records.
- Verify monthly totals against source records.
- Check that market comparisons use compatible units.
- Ensure rejected records do not accidentally enter clean analytical calculations.

## 7.8 Validation Reporting

Each validation run should record:

- Total records processed.
- Valid records.
- Invalid records.
- Duplicate records.
- Test records.
- Missing values.
- Failed validation rules.
- Resolution status.
- Processing date.

A separate data-quality note will summarize the issues identified, their impact and the actions taken.

---

# 8. Dashboard Design

## 8.1 Dashboard Objective

The Streamlit dashboard will provide an accessible view of historical business performance and market comparisons.

The dashboard must present understandable metrics rather than exposing raw technical data to business users.

## 8.2 Proposed Dashboard Sections

### Section 1 – Business Overview

Display:

- Total gross quantity.
- Total rejected quantity.
- Total accepted quantity.
- Total recorded transaction value.
- Total freight cost.
- Approved margin per kilogram.

### Section 2 – Buyer Performance

Display:

- Buyer-wise transaction volume.
- Buyer-wise rejection percentage.
- Buyer-wise freight cost.
- Buyer-wise margin per kilogram.
- Monthly buyer performance.

### Section 3 – Rejection Analytics

Display:

- Monthly rejected quantities.
- Rejection percentage trends.
- Buyer-wise rejection comparisons.
- Rejection-related financial impact where supported.

### Section 4 – Freight Analytics

Display:

- Total freight expenditure.
- Monthly freight trends.
- Buyer-wise freight comparison.
- Freight cost per kilogram.

### Section 5 – Payment Analytics

Display:

- Payment-delay trends.
- Average payment delay where meaningful.
- Buyer-wise payment performance.
- Outstanding payment information where supported.

### Section 6 – Market Comparison

Display:

- Kolar APMC daily modal prices.
- Minimum and maximum market prices.
- Client transaction prices.
- Market price differences.
- Market arrivals.
- Missing market-data dates.

## 8.3 Dashboard Filters

Proposed filters:

- Reporting month.
- Buyer.
- Commodity.
- Date range.

Filters should only be enabled when the underlying source data supports them.

## 8.4 Dashboard Data Rules

- Only validated analytical data should be displayed.
- Invalid and test records must be excluded.
- Missing market-data days must not be represented as zero-price days.
- Financial measures must use approved definitions.
- Each chart must display its unit.
- Aggregations must be consistent with the documented SQL definitions.

---

# 9. Reporting and Deliverables

## 9.1 Findings Report

The Phase 1 findings report will be limited to six pages.

It should summarize:

1. Business performance over the reporting period.
2. Buyer-wise performance.
3. Rejection impact.
4. Freight impact.
5. Payment-delay patterns.
6. Comparison with Kolar APMC market prices.
7. Important data limitations and observations.

The report must distinguish observed facts from interpretations.

## 9.2 Data Quality Note

The data-quality note will document:

- Input files received.
- Missing or incomplete files.
- Schema inconsistencies.
- Duplicate records.
- Test records.
- Invalid values.
- Missing values.
- Unit standardization.
- Market-data completeness.
- Excluded records and reasons.
- Outstanding data-quality issues.

## 9.3 Reproducibility

The complete workflow must support a one-command rebuild.

The rebuild process should:

1. Read the registered source files.
2. Load raw data.
3. Execute validation.
4. Perform approved transformations.
5. Generate clean analytical datasets.
6. Execute SQL measures.
7. Run automated checks.
8. Generate outputs.

The exact command and execution instructions must be documented in the repository README.

---

# 10. Repository Structure

Proposed repository organization:

```text
HarvestIQ/
│
├── data/
│   ├── raw/
│   │   ├── client/
│   │   └── market/
│   │
│   ├── processed/
│   │   ├── clean/
│   │   └── exceptions/
│   │
│   └── analytics/
│
├── src/
│   ├── ingestion/
│   │   ├── client_loader.py
│   │   └── market_loader.py
│   │
│   ├── validation/
│   │   ├── schema_checks.py
│   │   ├── transaction_checks.py
│   │   └── market_checks.py
│   │
│   ├── cleaning/
│   │   ├── transaction_cleaning.py
│   │   └── unit_standardization.py
│   │
│   ├── analytics/
│   │   ├── buyer_analysis.sql
│   │   ├── rejection_analysis.sql
│   │   ├── freight_analysis.sql
│   │   ├── payment_analysis.sql
│   │   └── market_comparison.sql
│   │
│   └── pipeline/
│       └── main.py
│
├── dashboard/
│   └── app.py
│
├── reports/
│   ├── findings_report.md
│   └── data_quality_note.md
│
├── tests/
│   ├── test_ingestion.py
│   ├── test_validation.py
│   ├── test_cleaning.py
│   └── test_analytics.py
│
├── docs/
│   └── data_dictionary.md
│
├── design.md
├── README.md
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── .github/
    └── workflows/
        └── ci.yml
```

This is a proposed structure. The final repository layout should be aligned with the team's agreed implementation.

---

# 11. Testing Strategy

Testing will be performed at multiple levels.

## 11.1 Unit Testing

Test individual functions for:

- Date parsing.
- Quantity conversion.
- Duplicate identification.
- Missing-value handling.
- Validation rules.
- Financial calculations.

## 11.2 Data Integration Testing

Verify that:

- All twelve monthly files can be ingested.
- Records retain source-file references.
- Validated records enter the clean layer.
- Exceptions are isolated.
- Market records are imported correctly.
- Analytical tables are generated successfully.

## 11.3 Reconciliation Testing

Compare:

- Raw record counts.
- Clean record counts.
- Exception record counts.
- Gross quantities.
- Rejected quantities.
- Transaction amounts.
- Monthly aggregations.

Every discrepancy must be investigated and documented.

## 11.4 Dashboard Testing

Verify:

- Dashboard loads successfully.
- Filters work correctly.
- Charts display the correct values.
- Missing data is handled correctly.
- Displayed totals reconcile with analytical tables.

## 11.5 Reproducibility Testing

Execute the documented rebuild process in the agreed environment and verify that it produces the expected outputs.

---

# 12. Security, Privacy and Data Governance

- Do not expose personal information in the dashboard.
- Use farmer codes or other non-identifying references where needed.
- Do not publish confidential client transaction records in a public GitHub repository.
- Restrict access to source files and generated datasets.
- Keep credentials and API keys out of source control.
- Use environment variables for sensitive configuration.
- Maintain source-file traceability.
- Preserve original input records.
- Document data exclusions and transformations.
- Avoid publishing private client information in reports or screenshots.

Repository visibility and data-sharing permissions must be confirmed before uploading client data.

---

# 13. Implementation Sequence and Approval Gates

The proposed implementation sequence is:

| Stage | Activity | Expected output |
|---|---|---|
| 1 | Requirements and design | Approved design document |
| 2 | Source-file inventory | Twelve-month file registry |
| 3 | Initial data ingestion | First data slice |
| 4 | Validation design | Documented validation rules |
| 5 | Cleaning and standardization | Validated datasets |
| 6 | Market-data integration | Kolar daily market table |
| 7 | Analytical modelling | SQL measures and tables |
| 8 | Dashboard development | Streamlit dashboard |
| 9 | Testing and reconciliation | Test results |
| 10 | Final documentation | Findings report and data-quality note |

**Approval gate:**

The design document must be submitted to the client for review before build work proceeds beyond the first data slice.

The following information must be recorded:

- Date the design document was sent.
- Person or client representative to whom it was sent.
- Approval status.
- Date approval was received.
- Any requested changes.
- Written authorization, if approval is provided through another written communication.

No implementation beyond the first data slice should proceed until client approval or written authorization is received.

---

# 14. Open Questions Requiring Client Confirmation

The following items should be clarified before finalizing the analytical definitions.

1. What is the official definition of realized revenue for the business?
2. Which expenses must be deducted when calculating actual margin per kilogram?
3. Should the margin denominator be gross quantity or accepted quantity?
4. How should rejected produce be valued financially?
5. Is freight recorded at transaction level, buyer level or through separate records?
6. Should freight be allocated across accepted quantity, gross quantity or another approved basis?
7. Which date should be used to calculate payment delays: transaction date, invoice date or due date?
8. How should partially paid transactions be represented?
9. Is Kolar APMC modal price the preferred benchmark for comparing client transaction prices?
10. Which price and arrival units are used in the public market-data records?
11. Are there any known duplicate, test or cancelled transaction records that should be treated specially?
12. Are there specific business rules for buyer-name standardization and transaction reconciliation?

These questions are intended to prevent incorrect financial interpretations and ensure that the final dashboard reflects the client's actual business practices.

---

# 15. Acceptance Criteria

Phase 1 will be considered ready for delivery when:

- All twelve monthly client files have been accounted for.
- Raw source data is preserved.
- Every source column has documented validation.
- Duplicate and test records are isolated and explained.
- Quantity units are standardized consistently.
- Kolar APMC market data covers the corresponding reporting period to the extent available.
- Market-data sources, download dates and missing days are documented.
- Analytical tables are generated successfully.
- SQL measures are documented and reconciled.
- Client-approved financial calculation definitions are implemented.
- The dashboard displays validated information.
- The findings report does not exceed six pages.
- The data-quality note is completed.
- Automated checks pass.
- The one-command rebuild process works.
- Documentation and repository structure are complete.

---

# 16. Approval and Change History

## Document Status

| Field | Value |
|---|---|
| Document | HarvestIQ Phase 1 Design |
| Version | 1.0 |
| Prepared date | 16 December 2026 |
| Sent to client date | [ACTUAL DATE SENT] |
| Client approval date | Pending |
| Approval status | Awaiting client review |
| Build beyond first data slice | On hold pending written approval |

## Change History

| Version | Date | Description |
|---|---|---|
| 1.0 | 16 December 2026 | Initial design document prepared for client review |

## Client Approval

**Client representative:** Pending

**Approval decision:** Pending

**Approval date:** Pending

**Comments / requested changes:** Pending

## 17. Task 4 – Measure Definitions and SQL Mapping

### 17.1 Purpose

Task 4 maps all ten BRD measures to their corresponding result tables. The SQL implementation is maintained in `Week 4/task 4/task4_measure_results.sql`.

### 17.2 Measure Definitions and Result Tables

| BRD Measure | Definition / Calculation | Result Table |
|---|---|---|
| Gross Quantity (kg) | Convert original transaction quantity into kilograms using approved unit conversions. Crate conversion requires confirmed crate weight. | `gross_quantity_result` |
| Rejected Quantity (kg) | Calculate rejected quantity using the confirmed rejection basis and applicable gross quantity. | `rejected_quantity_result` |
| Saleable Quantity (kg) | Gross quantity minus rejected quantity. | `saleable_quantity_result` |
| Rejection Rate (%) | Rejected quantity divided by gross quantity × 100. | `rejection_rate_result` |
| Payment Delay (days) | Payment Date minus Due Date. Due Date is currently unavailable. | `payment_delay_result` |
| Price Gap | Modern Trade transaction price minus Kolar APMC maximum price, subject to compatible units and categories. | `price_gap_result` |
| Freight per Saleable kg | Freight cost divided by saleable quantity in kg. | `freight_per_saleable_kg_result` |
| Rejection-Adjusted Margin | Sales proceeds minus procurement cost, freight and other approved costs; margin per kg uses saleable quantity. | `rejection_adjusted_margin_result` |
| Brand Standardisation | Preserve the raw brand and map it to an approved standard brand name. | `brand_standardisation_result` |
| Mixed-Grade Truck Allocation | Allocate truck quantity to each grade using its share of total purchase quantity for the same date and collection point. | `mixed_grade_truck_allocation_result` |

### 17.3 SQL Implementation

**SQL filename:** `Week 4/task 4/task4_measure_results.sql`

**Output database:** `harvestiq_task4_results.duckdb`

The SQL creates one result table for each of the ten BRD measures. Where required business inputs are unavailable or business rules remain unconfirmed, values are retained as NULL and the result status records the limitation. No unsupported assumptions or zero-filled calculations are applied.

### 17.4 Validation Reference

Detailed row counts, available and missing values, input requirements, assumptions and known limitations are documented in:

`Week 4/task 4/task4_measure_checklist.md`
---

**End of Document**

*HarvestIQ – Phase 1: Data Foundation and Market Analytics | v1.0.0*

**DATE OF SEND: 16/12/2026**
