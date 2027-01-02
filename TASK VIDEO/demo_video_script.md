# HarvestIQ Demo Video Script

**Target length:** 7 minutes 30 seconds maximum  
**Format:** Five speakers, 90 seconds maximum each  
**Video link/file:** Add the final recording link or filename here: `____________________`

## Part 1 — Project objective and architecture

**Speaker:** Member 1  
**Time limit:** 90 seconds  
**Show:** `README.md` and `design.md`

“HarvestIQ is a data foundation and market analytics project for Kolar Fresh
Agro Aggregators. The goal is to preserve source data, validate transaction
records, standardize safe measures, and prepare reliable Kolar market
analysis. The architecture separates raw inputs, validation, cleaned data,
analytical measures, documentation, and reproducible automation. I am showing
the project README and design document, which explain the business objective,
technology stack, data flow, and known limitations.”

## Part 2 — Source validation and data quality

**Speaker:** Member 2  
**Time limit:** 90 seconds  
**Show:** `Week 2/validate_transactions.py` and validation reports

“The validation layer checks all twelve monthly transaction files and all
eighteen source columns. It validates schemas, dates, numeric fields,
categories, duplicates, and missing values while preserving source lineage.
The result is 6,173 source rows with no hard validation failures. Exact
duplicates and repeated transaction IDs are flagged for review rather than
silently deleted. Personal fields are excluded from validation logs and
reports.”

## Part 3 — Week 4 Task 2 cleaning and reconciliation

**Speaker:** Member 3  
**Time limit:** 90 seconds  
**Show:** `Week 4/task 2/build_task2.py` and its data-quality report

“Task 2 profiles every observed date format and preserves the detected format.
Kg values remain in kilograms, Qtl values use the documented 100-kilogram
conversion, and Crates are not converted without an approved rule. Explicit
percentage rejection values are separated from unmarked crate-count values.
The pipeline reconciles 6,173 source rows to 6,173 clean rows and keeps
duplicates and suspicious records flagged for review.”

## Part 4 — Kolar mapping investigation and Task 4 measures

**Speaker:** Member 4  
**Time limit:** 90 seconds  
**Show:** `decision_log.md` and `Week 4/task 4/task4_measure_checklist.md`

“The collection-point mapping was investigated using Kolar-only purchase
records. VILLAGE is not a valid collection-point key because the same ten
villages occur at all three recognized Kolar points. MARKET is the stronger
candidate but is missing for 1,275 purchase records. PARTY_CODE and TRUCK_NO
cannot recover the missing assignments reliably, so no values were imputed.
Task 4 documents the BRD measures and leaves unsupported calculations
unfilled until business rules are confirmed.”

## Part 5 — Reproducibility, release and limitations

**Speaker:** Member 5  
**Time limit:** 90 seconds  
**Show:** `Week 4/task 3/release_note.md`, `Dockerfile`, and GitHub Actions

“The v1.0.0 release includes the task documentation, Docker rebuild, and
GitHub Actions verification. The clean-machine smoke test and Docker build
passed in GitHub Actions, and tag v1.0.0 points to the final release commit.
The main known limitation is that client source data is not published in the
repository, so the CI check uses a non-sensitive fixture. Client mapping
approval and final collection-point margin analysis remain pending. We will
rehearse this script with a phone timer and confirm that every speaker can
name their section and the file or screen they demonstrate.”

## Rehearsal checklist

- [ ] Each member reads only their assigned section.
- [ ] Each speaker stays within 90 seconds.
- [ ] Total recording remains below 8 minutes.
- [ ] Every speaker names their project area and shown file/screen.
- [ ] A phone timer is used during the practice run.
- [ ] Final video link or filename is added at the top of this file.
