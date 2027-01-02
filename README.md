# HarvestIQ-Phase-1-Data-Foundation-and-Market-Analytics-LogicVeda-
Built for Kolar Fresh Agro Aggregators Pvt. Ltd.

## Week 4 — Task 2

The completed validation, cleaning and reconciliation pipeline is in
[`Week 4/task 2`](Week%204/task%202/README.md). Run it from the repository root:

```bash
.venv/bin/python "Week 4/task 2/build_task2.py"
```

It preserves the monthly source files, profiles all observed date formats and
missing values, standardizes supported quantities, flags duplicates and
suspicious records, writes clean/quarantine CSVs, and rebuilds the DuckDB
database reproducibly.

## Week 4 — Task 3 and v1.0.0 release

Task 3 contains the clean-machine rebuild package, Dockerfile, GitHub Actions
workflow, and release note: [`Week 4/task 3`](Week%204/task%203/README.md).

- [Release note v1.0.0](Week%204/task%203/release_note.md)
- [Project design document](design.md)
