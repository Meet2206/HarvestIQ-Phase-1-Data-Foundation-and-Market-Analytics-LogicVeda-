#!/usr/bin/env python3
"""Build the Week 4 Task 2 validation, cleaning and profiling deliverables.

The source CSVs are read-only.  Every source row is retained in either the
clean or quarantine layer and keeps its source file and physical row number.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
from collections import Counter, defaultdict
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path

SOURCE_COLUMNS = (
    "TXN_NO", "TXN_DATE", "TYPE", "PARTY_CODE", "PARTY_NAME", "MOBILE",
    "VILLAGE", "VARIETY", "GRADE", "QTY", "UNIT", "RATE", "AMOUNT",
    "MARKET", "PAY_DATE", "REMARKS", "REJECT_PCT", "TRUCK_NO",
)
DATE_FORMATS = (
    ("iso", "%Y-%m-%d"), ("day-month-year", "%d-%m-%Y"),
    ("day-month-2digit-year", "%d-%m-%y"), ("day-month-name-2digit-year", "%d-%b-%y"),
    ("day-month-name-year", "%d-%b-%Y"), ("day/month/year", "%d/%m/%Y"),
    ("day/month-2digit-year", "%d/%m/%y"),
)
REJECT_RE = re.compile(r"^\s*(?P<number>\d+(?:\.\d+)?)\s*(?P<suffix>%|pct)?\s*$", re.I)
MONTH_RE = re.compile(r"_(\d{4})_(\d{2})\.csv$", re.I)


def parse_date(value: str) -> tuple[date | None, str | None]:
    value = value.strip()
    if not value:
        return None, None
    for name, fmt in DATE_FORMATS:
        try:
            return datetime.strptime(value, fmt).date(), name
        except ValueError:
            continue
    return None, None


def decimal(value: str) -> Decimal | None:
    try:
        return Decimal(value.strip()) if value.strip() else None
    except (InvalidOperation, ValueError):
        return None


def source_rows(input_dir: Path) -> list[dict]:
    rows: list[dict] = []
    for path in sorted(input_dir.glob("*.csv")):
        with path.open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            headers = tuple(reader.fieldnames or ())
            if headers != SOURCE_COLUMNS:
                raise ValueError(f"{path.name}: expected {SOURCE_COLUMNS}, found {headers}")
            for physical_row, raw in enumerate(reader, start=2):
                values = {column: (raw.get(column) or "") for column in SOURCE_COLUMNS}
                rows.append({"source_file": path.name, "source_row_number": physical_row, "values": values})
    if not rows:
        raise FileNotFoundError(f"No monthly CSV files found in {input_dir}")
    return rows


def write_csv(path: Path, fieldnames: list[str], rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, extrasaction="ignore", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def build(input_dir: Path, output_dir: Path, database: Path | None) -> dict:
    rows = source_rows(input_dir)
    exact_groups: defaultdict[tuple[str, tuple[str, ...]], list[int]] = defaultdict(list)
    txn_groups: defaultdict[str, list[int]] = defaultdict(list)
    for index, row in enumerate(rows):
        values = row["values"]
        exact_groups[(row["source_file"], tuple(values[c] for c in SOURCE_COLUMNS))].append(index)
        txn_groups[values["TXN_NO"].strip()].append(index)

    clean_rows: list[dict] = []
    quarantine_rows: list[dict] = []
    quality_rows: list[dict] = []
    format_counts: Counter[str] = Counter()
    payment_format_counts: Counter[str] = Counter()
    issue_counts: Counter[str] = Counter()
    missing_counts: Counter[str] = Counter()
    unit_counts: Counter[str] = Counter()
    rejection_type_counts: Counter[str] = Counter()
    amount_mismatch = 0
    negative_delays = 0

    for index, row in enumerate(rows):
        v = row["values"]
        for column in SOURCE_COLUMNS:
            if not v[column].strip():
                missing_counts[column] += 1
        txn_date, txn_fmt = parse_date(v["TXN_DATE"])
        pay_date, pay_fmt = parse_date(v["PAY_DATE"])
        if txn_fmt:
            format_counts[txn_fmt] += 1
        if pay_fmt:
            payment_format_counts[pay_fmt] += 1
        qty = decimal(v["QTY"])
        rate = decimal(v["RATE"])
        amount = decimal(v["AMOUNT"])
        reject_match = REJECT_RE.fullmatch(v["REJECT_PCT"].strip()) if v["REJECT_PCT"].strip() else None
        reject_value = Decimal(reject_match.group("number")) if reject_match else None
        reject_type = "missing"
        if reject_match:
            reject_type = "percentage" if reject_match.group("suffix") else "crate_count"
        rejection_type_counts[reject_type] += 1
        unit_counts[v["UNIT"].strip()] += 1

        issues: list[str] = []
        if not v["TXN_NO"].strip(): issues.append("missing_transaction_id")
        if txn_date is None: issues.append("invalid_transaction_date")
        if pay_date is not None and txn_date is not None and pay_date < txn_date:
            issues.append("negative_payment_delay")
            negative_delays += 1
        if qty is None or qty <= 0: issues.append("invalid_quantity")
        if rate is None or rate <= 0: issues.append("invalid_rate")
        if amount is None or amount <= 0: issues.append("invalid_amount")
        if v["UNIT"].strip() not in {"Crates", "Kg", "Qtl"}: issues.append("invalid_unit")
        if v["REJECT_PCT"].strip() and reject_match is None: issues.append("invalid_rejection_value")
        if reject_type == "percentage" and reject_value is not None and reject_value > 100:
            issues.append("rejection_percentage_over_100")
        expected_month = MONTH_RE.search(row["source_file"])
        if expected_month and txn_date and (txn_date.year, txn_date.month) != (int(expected_month.group(1)), int(expected_month.group(2))):
            issues.append("transaction_date_month_mismatch")

        duplicate_exact = len(exact_groups[(row["source_file"], tuple(v[c] for c in SOURCE_COLUMNS))]) > 1
        repeated_txn = len(txn_groups[v["TXN_NO"].strip()]) > 1
        if duplicate_exact: issues.append("exact_duplicate")
        if repeated_txn:
            group = txn_groups[v["TXN_NO"].strip()]
            distinct = {tuple(rows[i]["values"][c] for c in SOURCE_COLUMNS) for i in group}
            if len(distinct) > 1: issues.append("repeated_transaction_id_candidate")

        gross_kg: Decimal | None
        if qty is None:
            gross_kg = None
        elif v["UNIT"] == "Kg":
            gross_kg = qty
        elif v["UNIT"] == "Qtl":
            gross_kg = qty * Decimal(100)
        else:
            gross_kg = None
        rejected_kg = (gross_kg * reject_value / Decimal(100)) if gross_kg is not None and reject_type == "percentage" else None
        accepted_kg = gross_kg - rejected_kg if gross_kg is not None and rejected_kg is not None else None
        relation_ok = None
        if qty is not None and rate is not None and amount is not None:
            relation_ok = abs(amount - qty * rate) <= Decimal("0.01")
            if not relation_ok:
                amount_mismatch += 1

        for issue in issues:
            issue_counts[issue] += 1
        quality = {
            "source_file": row["source_file"], "source_row_number": row["source_row_number"],
            "transaction_id": v["TXN_NO"], "issue_flags": "|".join(issues),
            "is_quarantined": bool(issues), "is_exact_duplicate": duplicate_exact,
            "is_repeated_transaction_candidate": "repeated_transaction_id_candidate" in issues,
            "amount_relation_matches": relation_ok,
        }
        quality_rows.append(quality)
        clean = {
            "source_file": row["source_file"], "source_row_number": row["source_row_number"],
            "transaction_id": v["TXN_NO"].strip(), "transaction_date": txn_date or "",
            "transaction_date_format": txn_fmt or "", "party_code": v["PARTY_CODE"].strip(),
            "party_name": v["PARTY_NAME"].strip(), "commodity": "Tomato", "variety": v["VARIETY"].strip(),
            "grade": v["GRADE"].strip(), "market": v["MARKET"].strip(),
            "gross_quantity_original": qty or "", "quantity_unit": v["UNIT"].strip(),
            "gross_quantity_kg": gross_kg or "", "transaction_rate": rate or "", "gross_amount": amount or "",
            "rejected_raw": v["REJECT_PCT"].strip(), "rejection_measure_type": reject_type,
            "rejected_pct": reject_value if reject_type == "percentage" else "",
            "rejected_quantity_kg": rejected_kg or "", "accepted_quantity_kg": accepted_kg or "",
            "payment_date": pay_date or "", "payment_date_format": pay_fmt or "",
            "payment_delay_days": (pay_date - txn_date).days if pay_date and txn_date else "",
        }
        hard_issues = [issue for issue in issues if issue not in {
            "exact_duplicate", "repeated_transaction_id_candidate", "negative_payment_delay",
        }]
        quality["is_quarantined"] = bool(hard_issues)
        if hard_issues:
            quarantine_rows.append({**quality, "reason": ";".join(hard_issues)})
        else:
            clean_rows.append(clean)

    clean_fields = list(clean_rows[0]) if clean_rows else []
    write_csv(output_dir / "clean_transactions.csv", clean_fields, clean_rows)
    write_csv(output_dir / "quarantined_records.csv", list(quarantine_rows[0]) if quarantine_rows else ["source_file", "source_row_number", "transaction_id", "reason"], quarantine_rows)
    write_csv(output_dir / "row_quality_flags.csv", list(quality_rows[0]), quality_rows)
    write_csv(output_dir / "date_format_profile.csv", ["field", "format", "record_count"],
              [{"field": "TXN_DATE", "format": k, "record_count": v} for k, v in sorted(format_counts.items())] +
              [{"field": "PAY_DATE", "format": k, "record_count": v} for k, v in sorted(payment_format_counts.items())])
    write_csv(output_dir / "missing_value_profile.csv", ["column", "blank_count"],
              [{"column": column, "blank_count": missing_counts[column]} for column in SOURCE_COLUMNS])

    summary = {
        "source_files": len({r["source_file"] for r in rows}), "source_rows": len(rows),
        "clean_rows": len(clean_rows), "quarantined_rows": len(quarantine_rows),
        "exact_duplicate_rows_flagged": sum(len(g) for g in exact_groups.values() if len(g) > 1),
        "repeated_transaction_candidate_rows": sum(len(txn_groups[k]) for k in txn_groups if k and len({tuple(rows[i]["values"][c] for c in SOURCE_COLUMNS) for i in txn_groups[k]}) > 1),
        "date_formats": dict(format_counts), "payment_date_formats": dict(payment_format_counts),
        "quantity_units": dict(unit_counts), "rejection_measure_types": dict(rejection_type_counts),
        "issue_counts": dict(issue_counts), "amount_relation_mismatch_rows": amount_mismatch,
        "negative_payment_delay_rows": negative_delays,
        "missing_values": dict(missing_counts),
    }
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "summary.json").write_text(json.dumps(summary, indent=2, default=str) + "\n", encoding="utf-8")
    report = ["# Week 4 Task 2 — Data quality and cleaning report", "", "## Reconciliation", "",
              f"- Source files: **{summary['source_files']}**", f"- Source rows: **{summary['source_rows']}**",
              f"- Clean rows: **{summary['clean_rows']}**", f"- Quarantined rows: **{summary['quarantined_rows']}**",
              f"- Reconciliation: **{'PASS' if summary['source_rows'] == summary['clean_rows'] + summary['quarantined_rows'] else 'FAIL'}**", "",
              "## Decisions", "", "- All raw values are preserved in the source files; this pipeline never edits them.",
              "- Dates support all formats observed in the source and retain the detected format.",
              "- Kg is unchanged and Qtl is converted using 1 Qtl = 100 Kg. Crates remain unconverted because no crate-to-kg rule was supplied.",
              "- Explicit `%`/`pct` rejection values are percentages. Unmarked rejection values remain crate counts and are not converted to kilograms.",
              "- Exact duplicates and repeated transaction IDs are flagged, not deleted.", "",
              "## Findings", "", f"- Transaction-date formats: `{dict(format_counts)}`.",
              f"- Payment-date formats: `{dict(payment_format_counts)}`.", f"- Quantity units: `{dict(unit_counts)}`.",
              f"- Rejection semantics: `{dict(rejection_type_counts)}`.",
              f"- Missing values are profiled in `missing_value_profile.csv`; optional blanks are retained as missing.",
              f"- Amount-vs-rate×quantity mismatches: **{amount_mismatch}** (reported only; no formula was forced).",
              f"- Negative payment delays: **{negative_delays}** (retained for review).", "",
              "Detailed outputs are in this directory. `row_quality_flags.csv` contains lineage and issue flags; `quarantined_records.csv` contains records excluded from the clean analytical layer.", ""]
    (output_dir / "data_quality_report.md").write_text("\n".join(report), encoding="utf-8")

    if database:
        try:
            import duckdb
            database.parent.mkdir(parents=True, exist_ok=True)
            con = duckdb.connect(str(database))
            try:
                base = str(output_dir.resolve()).replace("'", "''")
                source = str(input_dir.resolve()).replace("'", "''")
                con.execute(f"CREATE OR REPLACE TABLE raw_transactions AS SELECT * FROM read_csv_auto('{source}/*.csv', header=true, union_by_name=true, filename=true)")
                con.execute(f"CREATE OR REPLACE TABLE clean_transactions AS SELECT * FROM read_csv_auto('{base}/clean_transactions.csv', header=true)")
                con.execute(f"CREATE OR REPLACE TABLE quarantined_records AS SELECT * FROM read_csv_auto('{base}/quarantined_records.csv', header=true, union_by_name=true)")
                con.execute(f"CREATE OR REPLACE TABLE row_quality_flags AS SELECT * FROM read_csv_auto('{base}/row_quality_flags.csv', header=true)")
                con.execute("CREATE OR REPLACE TABLE reconciliation AS SELECT (SELECT count(*) FROM raw_transactions) AS clean_rows, (SELECT count(*) FROM quarantined_records) AS quarantined_rows")
            finally:
                con.close()
        except ImportError as exc:
            raise RuntimeError("DuckDB is required to build the Week 4 database; install requirements.txt") from exc
    return summary


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input-dir", type=Path, default=Path("KFA_tomato_trades_Dec25_Nov26"))
    parser.add_argument("--output-dir", type=Path, default=Path("Week 4/task 2/reports"))
    parser.add_argument("--database", type=Path, default=Path("Week 4/task 2/harvestiq_week4_task2.duckdb"))
    args = parser.parse_args()
    summary = build(args.input_dir, args.output_dir, args.database)
    print(json.dumps(summary, indent=2, default=str))


if __name__ == "__main__":
    main()
