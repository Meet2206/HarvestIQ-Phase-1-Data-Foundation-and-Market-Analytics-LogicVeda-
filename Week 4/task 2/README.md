# Week 4 — Task 2: data quality, cleaning and reconciliation

Run from the repository root:

```bash
.venv/bin/python "Week 4/task 2/build_task2.py"
```

The command reads the 12 monthly transaction files without modifying them and
creates `reports/` plus `harvestiq_week4_task2.duckdb`.

Every row has source-file and physical source-row lineage. Rows with hard
validation issues are written to `quarantined_records.csv`; exact duplicates,
repeated transaction IDs, date formats, and calculation checks are reported
without silently deleting data. The clean layer contains only rows with no
hard validation issue.

Important business rules are deliberately conservative: Kg is unchanged, Qtl
is converted to 100 Kg, Crates are not converted, explicit `%`/`pct` rejection
values are percentages, and unmarked rejection values remain crate counts.
