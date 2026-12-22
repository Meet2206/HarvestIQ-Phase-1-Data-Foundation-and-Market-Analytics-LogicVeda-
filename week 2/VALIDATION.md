# HarvestIQ transaction validation

## Run

From the repository root:

```bash
python3 "week 2/load_transactions.py"
```

Optional paths:

```bash
python3 "week 2/load_transactions.py" --input-dir KFA_tomato_trades_Dec25_Nov26 --output-dir "week 2/reports" --rules "week 2/validation_rules.json"
```

Every invocation discovers the monthly CSVs, reads them as text, validates all
18 source columns, prints one PASS/FAIL result per file and column, and exits
non-zero if a hard rule fails. Source CSV files are never edited, renamed, or
deleted.

## Outputs

- `reports/validation_results.csv`: one result per source file and column,
  including expected type, condition, reason, missing count, invalid count and
  status.
- `reports/duplicate_test_rows.csv`: exact duplicate rows and repeated
  `TXN_NO` candidates with source filename, physical source row, reason and
  non-personal identifiers.
- `reports/load_summary.csv`: source/load reconciliation and duplicate/test
  counts per file.

Names and mobile numbers are deliberately excluded from logs and reports.

## Rules and limitations

The complete column-level contract is in `validation_rules.json`. `VILLAGE` is
retained as the collection-point identifier for this slice. Raw values are not
silently remapped, and quantity units are validated but not converted here.

Rows are flagged as `exact_duplicate` only when all 18 source-column values are
identical within one file. Repeated `TXN_NO` values with differing details are
labelled `repeated_txn_no_candidate`, not confirmed duplicates.

The BRD/design materials do not provide an approved test-row criterion. The
implementation therefore classifies zero rows as test rows rather than guessing
from arbitrary text.

The source filename month is used to check `TXN_DATE` month alignment. Accepted
raw categorical labels are the labels observed in the supplied twelve files;
new labels fail until documented. `REJECT_PCT` is syntax-checked only. Its
percentage-versus-crate meaning is preserved for the approved transformation
and is not inferred by this loader.

## Executed results

Run executed against all 12 supplied monthly files:

- Source rows: 6,173
- Loaded rows: 6,173
- Column checks: 216 (12 files x 18 columns)
- Column results: 216 PASS, 0 FAIL
- Invalid data-type/business-value rows: 0
- Exact duplicate rows reported: 98
- Repeated `TXN_NO` candidate rows reported: 26
- Test rows classified: 0 (no approved criterion)
- Unit tests: 3 passed

Observed allowed blanks are recorded in `reports/validation_results.csv` and
are not converted to zero or fabricated values. Aggregate blank counts are:
`PARTY_CODE` 261, `MOBILE` 1,883, `VILLAGE` 1,084, `MARKET` 1,275,
`PAY_DATE` 438, `REMARKS` 2,297, `REJECT_PCT` 1,553, and `TRUCK_NO` 5,632.
