# source

- Source: client-provided files in `KFA_tomato_trades_Dec25_Nov26/`.
- The folder contains 12 original monthly CSV files. These files are the only data used for this client-only slice.
- Source URL: NOT PROVIDED in the client files; not invented.
- No original client CSV was edited, overwritten, renamed, or combined.
- SHA-256 manifest: `Week 3/client_transaction_checksums.json`.
- Checksum result: `CHECKSUM_MATCH` for all 12 client files before and after the read-only verification step.

# download date

- Client-file receipt/download date: NOT PROVIDED in the client files.
- The monthly periods represented are December 2025 through November 2026. These reporting periods are not being treated as download dates.

# markets and commodity

- Commodity: tomato, based on the client-provided folder name and project scope.
- Transaction date range: `2025-12-01` through `2026-11-30`.
- Total transaction rows: 6,173.
- All 365 calendar dates in the approved transaction range occur at least once in the supplied files.
- Raw `MARKET` labels are preserved exactly as supplied: blank/unspecified, Azadpur, Chintamani, Direct-MT, Hosur, KOLAR, Kolar, Kolar APMC, Kolar yard, Mulbagal point, and Srinivaspur point.
- No market-name remapping was applied.
- Available columns: `TXN_NO`, `TXN_DATE`, `TYPE`, `PARTY_CODE`, `PARTY_NAME`, `MOBILE`, `VILLAGE`, `VARIETY`, `GRADE`, `QTY`, `UNIT`, `RATE`, `AMOUNT`, `MARKET`, `PAY_DATE`, `REMARKS`, `REJECT_PCT`, `TRUCK_NO`.
- Public Agmarknet fields such as arrivals, minimum price, maximum price, modal price, public source URL and public download date are not present in these 12 files.

# missing days

- Missing days below mean no transaction row exists for that raw `MARKET` label on that calendar date. They are not interpreted as market closures, holidays, zero arrivals, or zero prices.
- Blank/unspecified market: 15 missing days; observed on 350 days.
- Azadpur: 239 missing days; observed on 126 days.
- Chintamani: 242 missing days; observed on 123 days.
- Direct-MT: 236 missing days; observed on 129 days.
- Hosur: 234 missing days; observed on 131 days.
- KOLAR: 249 missing days; observed on 116 days.
- Kolar: 240 missing days; observed on 125 days.
- Kolar APMC: 251 missing days; observed on 114 days.
- Kolar yard: 16 missing days; observed on 349 days.
- Mulbagal point: 11 missing days; observed on 354 days.
- Srinivaspur point: 12 missing days; observed on 353 days.
- No transaction dates were added, filled, or hand-edited.
- Agmarknet/public-market missing days are outside this client-only slice because no public-market fields are present in the supplied files.
