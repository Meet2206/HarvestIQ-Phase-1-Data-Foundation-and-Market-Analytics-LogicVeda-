# source

- Official source: [data.gov.in — Variety-wise Daily Market Prices Data of Commodity](https://data.gov.in/resource/variety-wise-daily-market-prices-data-commodity).
- The supplied Week 3 notebook identifies the dataset as `Variety-wise Daily Market Prices Data of Commodity`, sourced from data.gov.in.
- Raw public files: 12 monthly CSV files in `Week 3/agmarknet_karnataka_raw/`, covering December 2025 through November 2026.
- The raw files remain unchanged. Kolar-only rows are written separately to `Week 3/cleaned_kolar_apmc_tomato_Dec2025_Nov2026.csv`.
- Public checksum manifest: `Week 3/public_data_checksums.json`.
- Before/after checksum result: `CHECKSUM_MATCH` for all 12 original raw public files.

# download date

- Download date: `2026-12-28`, recorded in the supplied `Week 3/03_Market_Data_Download.ipynb`.

# markets and commodity

- Commodity: Tomato.
- State: Karnataka.
- Market used: Kolar APMC only.
- Approved date range: `2025-12-01` through `2026-11-30`.
- Kolar-only cleaned table: 365 rows covering the full approved date range.
- Public fields: `Arrival Date`, `Arrivals (Metric Tonnes)`, `Variety`, `Minimum Price (Rs./Quintal)`, `Maximum Price (Rs./Quintal)`, and `Modal Price (Rs./Quintal)`.
- Chintamani APMC records present in the supplied combined table were excluded because this task uses Kolar APMC only.

# missing days

- Kolar APMC / Tomato: none are missing.
- The Kolar-only table contains one observation for every calendar date from `2025-12-01` through `2026-11-30`.
- No missing date was filled with zero, estimated, or previous-day data.
- No original public-file value was hand-edited. All filtering was performed into a separate derived output.
