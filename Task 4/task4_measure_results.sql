-- HarvestIQ - Task 4
-- BRD Measure Result Tables
--
-- Source databases:
--   harvestiq_week3.duckdb
--   HarvestIQ_Raw.duckdb
--
-- Output database:
--   harvestiq_task4_results.duckdb
--
-- Purpose:
--   Create and validate separate result tables for BRD measures.
--
-- Important:
--   Source databases must be attached in read-only mode.
--   Do not modify the original source tables.
--   Do not assume missing business values.

-- Connect to the source databases in read-only mode.
ATTACH 'harvestiq_week3.duckdb' AS clean_source (READ_ONLY);
ATTACH 'HarvestIQ_Raw.duckdb' AS raw_source (READ_ONLY);


-- Measure 1: Gross Quantity in Kilograms
-- BRD Sections: 7.2 and 10.1

CREATE OR REPLACE TABLE gross_quantity_result AS
SELECT
    source_file,
    source_row_number,
    transaction_id,
    transaction_date,
    gross_quantity_original,
    quantity_unit,
    gross_quantity_kg,

    CASE
        WHEN gross_quantity_kg IS NOT NULL
            THEN 'AVAILABLE'
        WHEN quantity_unit = 'Crates'
            THEN 'PENDING_CRATE_WEIGHT'
        ELSE 'MISSING_QUANTITY'
    END AS calculation_status

FROM clean_source.main.clean_transactions;

-- Measure 2: Rejected Quantity in Kilograms
-- BRD Sections: 7.1 and 7.2
-- Crate-count conversion is not calculated because crate weight is unconfirmed.

CREATE OR REPLACE TABLE rejected_quantity_result AS
SELECT
    source_file,
    source_row_number,
    transaction_id,
    transaction_date,
    gross_quantity_kg,
    rejected_pct,

    CASE
        WHEN gross_quantity_kg IS NOT NULL
             AND rejected_pct IS NOT NULL
        THEN NULL
        ELSE NULL
    END AS rejected_quantity_kg,

    CASE
        WHEN gross_quantity_kg IS NULL
            THEN 'PENDING_GROSS_QUANTITY'
        WHEN rejected_pct IS NULL
            THEN 'MISSING_REJECTION_PERCENTAGE'
        ELSE 'PENDING_BASIS_CONFIRMATION'
    END AS calculation_status

FROM clean_source.main.clean_transactions;

-- Measure 3: Saleable Quantity in Kilograms
-- BRD Sections: 7.2 and 10.1
-- Calculation is pending until rejected quantity basis is confirmed.

CREATE OR REPLACE TABLE saleable_quantity_result AS
SELECT
    source_file,
    source_row_number,
    transaction_id,
    transaction_date,
    gross_quantity_kg,
    rejected_quantity_kg,

    NULL AS saleable_quantity_kg,

    'PENDING_REJECTION_BASIS_CONFIRMATION' AS calculation_status

FROM rejected_quantity_result;

-- Measure 4: Rejection Rate (%)
-- BRD Sections: 10.1 and 10.3
-- Received quantity and confirmed rejected quantity basis are unavailable.

CREATE OR REPLACE TABLE rejection_rate_result AS
SELECT
    source_file,
    source_row_number,
    transaction_id,
    transaction_date,
    gross_quantity_kg,
    rejected_quantity_kg,
    NULL AS rejection_rate_pct,
    'PENDING_INPUT_CONFIRMATION' AS calculation_status
FROM rejected_quantity_result;

-- Measure 5: Payment Delay (Days)
-- BRD Sections: 7.9 and 10.7
-- BRD formula: Payment Date - Due Date.
-- Due date is unavailable in the supplied transaction data.

CREATE OR REPLACE TABLE payment_delay_result AS
SELECT
    source_file,
    source_row_number,
    transaction_id,
    transaction_date,
    payment_date,
    NULL AS due_date,
    NULL AS payment_delay_days,
    CASE
        WHEN payment_date IS NULL
            THEN 'MISSING_PAYMENT_DATE'
        ELSE 'MISSING_DUE_DATE'
    END AS calculation_status
FROM clean_source.main.clean_transactions;

-- Measure 6: Modern Trade Price Gap (Rs./Quintal)
-- BRD Sections: 7.7 and 10.5
-- BRD formula: Modern Trade Price - Kolar APMC Maximum Price.
-- Unit and variety/grade compatibility require confirmation.

CREATE OR REPLACE TABLE price_gap_result AS
SELECT
    transaction_id,
    transaction_date AS modern_trade_date,
    t.variety AS modern_trade_variety,
    t.grade AS modern_trade_grade,
    quantity_unit,
    transaction_rate AS modern_trade_price,
    m.market_date AS kolar_market_date,
    m.variety AS kolar_variety,
    m.max_price AS kolar_apmc_max_price,
    m.price_unit AS kolar_price_unit,
    NULL AS absolute_price_difference,
    NULL AS percentage_price_difference,
    CASE
        WHEN m.max_price IS NULL
            THEN 'UNMATCHED_KOLAR_DATE'
        ELSE 'PENDING_UNIT_AND_CATEGORY_CONFIRMATION'
    END AS calculation_status
FROM clean_source.main.clean_transactions t
LEFT JOIN clean_source.main.market_prices_daily m
    ON t.transaction_date = m.market_date
    AND m.market_name ILIKE '%Kolar%'
WHERE t.market ILIKE '%Direct-MT%';

-- Measure 7: Freight per Saleable kg
-- BRD Section: 10.3
-- Freight cost is unavailable in the supplied data.

CREATE OR REPLACE TABLE freight_per_saleable_kg_result AS
SELECT
    source_file,
    source_row_number,
    transaction_id,
    transaction_date,
    saleable_quantity_kg,
    NULL AS freight_cost,
    NULL AS freight_per_saleable_kg,
    'UNAVAILABLE_FREIGHT_COST' AS calculation_status
FROM (
    SELECT
        g.source_file,
        g.source_row_number,
        g.transaction_id,
        g.transaction_date,
        s.saleable_quantity_kg
    FROM clean_source.main.clean_transactions g
    LEFT JOIN saleable_quantity_result s
        ON g.source_file = s.source_file
        AND g.source_row_number = s.source_row_number
);

-- Measure 8: Rejection-Adjusted Margin per Saleable kg
-- BRD Sections: 7.3 and 10.1
-- Required cost and saleable quantity inputs are incomplete.

CREATE OR REPLACE TABLE rejection_adjusted_margin_result AS
SELECT
    source_file,
    source_row_number,
    transaction_id,
    transaction_date,
    NULL AS sales_proceeds,
    NULL AS procurement_cost,
    NULL AS freight_cost,
    NULL AS other_approved_costs,
    saleable_quantity_kg,
    NULL AS rejection_adjusted_margin,
    NULL AS margin_per_saleable_kg,
    'UNAVAILABLE_REQUIRED_COST_INPUTS' AS calculation_status
FROM (
    SELECT
        g.source_file,
        g.source_row_number,
        g.transaction_id,
        g.transaction_date,
        s.saleable_quantity_kg
    FROM clean_source.main.clean_transactions g
    LEFT JOIN saleable_quantity_result s
        ON g.source_file = s.source_file
        AND g.source_row_number = s.source_row_number
);

-- Measure 9: Brand Standardisation
-- BRD Section: 7.4
-- Raw brand input is unavailable.

CREATE OR REPLACE TABLE brand_standardisation_result AS
SELECT
    source_file,
    source_row_number,
    transaction_id,
    transaction_date,
    NULL AS raw_brand,
    NULL AS standardised_brand,
    'UNAVAILABLE_RAW_BRAND' AS calculation_status
FROM clean_source.main.clean_transactions;

-- Measure 10: Mixed-Grade Truck Allocation
-- BRD Sections: 7.5 and 10.6
-- Purchase-to-truck linkage and total truck quantity are unavailable.

CREATE OR REPLACE TABLE mixed_grade_truck_allocation_result AS
SELECT
    source_file,
    source_row_number,
    transaction_id,
    transaction_date,
    market AS collection_point_raw,
    grade,
    gross_quantity_original,
    quantity_unit,
    gross_quantity_kg,
    NULL AS total_truck_quantity,
    NULL AS grade_purchase_share,
    NULL AS allocated_truck_quantity,
    'UNAVAILABLE_PURCHASE_TRUCK_LINKAGE' AS calculation_status
FROM clean_source.main.clean_transactions;