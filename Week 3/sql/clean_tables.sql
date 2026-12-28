-- HarvestIQ Week 3 clean analytical tables.
-- Raw CSV files are read-only inputs. No UPDATE or DELETE is applied to them.
-- The two business measures below are defined once and reused downstream:
--   payment_delay_days = payment_date - transaction_date
--   price_gap_rs_per_quintal = transaction_rate - Kolar modal price,
--     calculated only when the client UNIT is Qtl; other unit conversions
--     require client approval and therefore remain NULL.

CREATE OR REPLACE TABLE measure_definitions AS
SELECT * FROM (VALUES
    ('payment_delay_days', 'DATE_DIFF(day, transaction_date, payment_date)', 'Days; NULL when PAY_DATE is blank or unparseable.'),
    ('price_gap_rs_per_quintal', 'transaction_rate - modal_price', 'Only calculated for UNIT = Qtl because the public modal price is Rs./Quintal.'),
    ('gross_quantity_kg', 'QTY for Kg; QTY * 100 for Qtl; NULL for Crates', 'Crate conversion is not supplied by the client and is not guessed.'),
    ('rejected_quantity_kg', 'gross_quantity_kg * rejected_pct / 100', 'NULL when quantity conversion or REJECT_PCT is unavailable.'),
    ('accepted_quantity_kg', 'gross_quantity_kg - rejected_quantity_kg', 'NULL when either required input is unavailable.')
) AS t(measure_name, formula, definition_note);

CREATE OR REPLACE VIEW raw_transactions AS
SELECT *
FROM read_csv_auto(
    'KFA_tomato_trades_Dec25_Nov26/*.csv',
    header = true,
    filename = true,
    union_by_name = true
);

CREATE OR REPLACE TABLE clean_transactions AS
WITH parsed AS (
    SELECT
        filename AS source_file,
        row_number() OVER (PARTITION BY filename ORDER BY TXN_NO, TXN_DATE, PARTY_CODE) AS source_row_number,
        TXN_NO AS transaction_id,
        CASE
            WHEN regexp_matches(trim(TXN_DATE), '^[0-9]{4}-[0-9]{1,2}-[0-9]{1,2}$') THEN try_strptime(trim(TXN_DATE), '%Y-%m-%d')
            WHEN regexp_matches(trim(TXN_DATE), '^[0-9]{1,2}-[0-9]{1,2}-[0-9]{4}$') THEN try_strptime(trim(TXN_DATE), '%d-%m-%Y')
            WHEN regexp_matches(trim(TXN_DATE), '^[0-9]{1,2}-[0-9]{1,2}-[0-9]{2}$') THEN try_strptime(trim(TXN_DATE), '%d-%m-%y')
            WHEN regexp_matches(trim(TXN_DATE), '^[0-9]{1,2}-[A-Za-z]{3}-[0-9]{2}$') THEN try_strptime(trim(TXN_DATE), '%d-%b-%y')
            WHEN regexp_matches(trim(TXN_DATE), '^[0-9]{1,2}-[A-Za-z]{3}-[0-9]{4}$') THEN try_strptime(trim(TXN_DATE), '%d-%b-%Y')
            WHEN regexp_matches(trim(TXN_DATE), '^[0-9]{1,2}/[0-9]{1,2}/[0-9]{4}$') THEN try_strptime(trim(TXN_DATE), '%d/%m/%Y')
            WHEN regexp_matches(trim(TXN_DATE), '^[0-9]{1,2}/[0-9]{1,2}/[0-9]{2}$') THEN try_strptime(trim(TXN_DATE), '%d/%m/%y')
            ELSE NULL
        END::DATE AS transaction_date,
        PARTY_CODE AS party_code,
        PARTY_NAME AS party_name,
        VARIETY AS variety,
        GRADE AS grade,
        try_cast(QTY AS DECIMAL(18, 4)) AS gross_quantity_original,
        UNIT AS quantity_unit,
        try_cast(RATE AS DECIMAL(18, 4)) AS transaction_rate,
        try_cast(AMOUNT AS DECIMAL(18, 4)) AS gross_amount,
        MARKET AS market,
        CASE
            WHEN regexp_matches(trim(PAY_DATE), '^[0-9]{4}-[0-9]{1,2}-[0-9]{1,2}$') THEN try_strptime(trim(PAY_DATE), '%Y-%m-%d')
            WHEN regexp_matches(trim(PAY_DATE), '^[0-9]{1,2}-[0-9]{1,2}-[0-9]{4}$') THEN try_strptime(trim(PAY_DATE), '%d-%m-%Y')
            WHEN regexp_matches(trim(PAY_DATE), '^[0-9]{1,2}-[0-9]{1,2}-[0-9]{2}$') THEN try_strptime(trim(PAY_DATE), '%d-%m-%y')
            WHEN regexp_matches(trim(PAY_DATE), '^[0-9]{1,2}-[A-Za-z]{3}-[0-9]{2}$') THEN try_strptime(trim(PAY_DATE), '%d-%b-%y')
            WHEN regexp_matches(trim(PAY_DATE), '^[0-9]{1,2}-[A-Za-z]{3}-[0-9]{4}$') THEN try_strptime(trim(PAY_DATE), '%d-%b-%Y')
            WHEN regexp_matches(trim(PAY_DATE), '^[0-9]{1,2}/[0-9]{1,2}/[0-9]{4}$') THEN try_strptime(trim(PAY_DATE), '%d/%m/%Y')
            WHEN regexp_matches(trim(PAY_DATE), '^[0-9]{1,2}/[0-9]{1,2}/[0-9]{2}$') THEN try_strptime(trim(PAY_DATE), '%d/%m/%y')
            ELSE NULL
        END::DATE AS payment_date,
        try_cast(regexp_extract(REJECT_PCT, '[0-9]+(?:\\.[0-9]+)?', 0) AS DECIMAL(8, 3)) AS rejected_pct
    FROM raw_transactions
), standardized AS (
    SELECT
        *,
        CASE
            WHEN quantity_unit = 'Kg' THEN gross_quantity_original
            WHEN quantity_unit = 'Qtl' THEN gross_quantity_original * 100
            ELSE NULL
        END AS gross_quantity_kg
    FROM parsed
)
SELECT
    source_file,
    source_row_number,
    transaction_id,
    transaction_date,
    party_code,
    party_name,
    'Tomato' AS commodity,
    variety,
    grade,
    market,
    gross_quantity_original,
    quantity_unit,
    gross_quantity_kg,
    transaction_rate,
    gross_amount,
    rejected_pct,
    CASE WHEN gross_quantity_kg IS NOT NULL AND rejected_pct IS NOT NULL
         THEN gross_quantity_kg * rejected_pct / 100 ELSE NULL END AS rejected_quantity_kg,
    CASE WHEN gross_quantity_kg IS NOT NULL AND rejected_pct IS NOT NULL
         THEN gross_quantity_kg - (gross_quantity_kg * rejected_pct / 100) ELSE NULL END AS accepted_quantity_kg,
    payment_date,
    CASE WHEN transaction_date IS NOT NULL AND payment_date IS NOT NULL
         THEN date_diff('day', transaction_date, payment_date) ELSE NULL END AS payment_delay_days
FROM standardized;

CREATE OR REPLACE TABLE market_prices_daily AS
SELECT
    try_cast("Arrival Date" AS DATE) AS market_date,
    "Market" AS market_name,
    'Tomato' AS commodity,
    "Variety" AS variety,
    try_cast("Minimum Price (Rs./Quintal)" AS DECIMAL(18, 4)) AS min_price,
    try_cast("Maximum Price (Rs./Quintal)" AS DECIMAL(18, 4)) AS max_price,
    try_cast("Modal Price (Rs./Quintal)" AS DECIMAL(18, 4)) AS modal_price,
    try_cast("Arrivals (Metric Tonnes)" AS DECIMAL(18, 4)) AS arrivals_metric_tonnes,
    'Metric Tonnes' AS arrival_unit,
    'Rs./Quintal' AS price_unit,
    'data.gov.in' AS source_name,
    DATE '2026-12-28' AS source_download_date,
    "Source_File" AS source_record_reference
FROM read_csv_auto(
    'Week 3/Tomato_Kolar_Chintamani_Dec2025_Nov2026.csv',
    header = true
)
WHERE "Market" = 'Kolar APMC';

CREATE OR REPLACE TABLE transaction_market_measures AS
SELECT
    t.*,
    m.market_date,
    m.modal_price AS kolar_modal_price,
    m.min_price AS kolar_min_price,
    m.max_price AS kolar_max_price,
    m.arrivals_metric_tonnes AS kolar_arrivals_metric_tonnes,
    CASE
        WHEN t.quantity_unit = 'Qtl'
             AND t.transaction_rate IS NOT NULL
             AND m.modal_price IS NOT NULL
        THEN t.transaction_rate - m.modal_price
        ELSE NULL
    END AS price_gap_rs_per_quintal
FROM clean_transactions t
LEFT JOIN market_prices_daily m
    ON t.market = 'Kolar APMC'
   AND t.transaction_date = m.market_date;

CREATE OR REPLACE TABLE monthly_measures AS
SELECT
    date_trunc('month', transaction_date)::DATE AS reporting_month,
    market,
    count(*) AS transaction_count,
    sum(gross_quantity_kg) AS gross_quantity_kg,
    sum(rejected_quantity_kg) AS rejected_quantity_kg,
    sum(accepted_quantity_kg) AS accepted_quantity_kg,
    sum(gross_amount) AS gross_amount,
    avg(payment_delay_days) AS average_payment_delay_days,
    avg(price_gap_rs_per_quintal) AS average_price_gap_rs_per_quintal
FROM transaction_market_measures
GROUP BY 1, 2;
