#!/usr/bin/env python3
"""Reusable, privacy-safe validation for HarvestIQ transaction CSV files."""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from collections import defaultdict
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path

RULES_PATH = Path(__file__).with_name("validation_rules.json")
DEFAULT_INPUT_DIR = RULES_PATH.parent.parent / "KFA_tomato_trades_Dec25_Nov26"
DEFAULT_OUTPUT_DIR = RULES_PATH.parent / "reports"
EXPECTED_COLUMNS = (
    "TXN_NO", "TXN_DATE", "TYPE", "PARTY_CODE", "PARTY_NAME", "MOBILE",
    "VILLAGE", "VARIETY", "GRADE", "QTY", "UNIT", "RATE", "AMOUNT",
    "MARKET", "PAY_DATE", "REMARKS", "REJECT_PCT", "TRUCK_NO",
)
DATE_FORMATS = ("%Y-%m-%d", "%d-%m-%Y", "%d-%m-%y", "%d-%b-%y", "%d/%m/%Y", "%d/%m/%y")
REJECTION_PATTERN = re.compile(r"^\s*\d+(?:\.\d+)?\s*(?:(?:%|pct))?\s*$", re.IGNORECASE)


def load_rules(path: Path = RULES_PATH) -> dict:
    with path.open("r", encoding="utf-8") as handle:
        rules = json.load(handle)
    if tuple(rules.get("columns", {})) != EXPECTED_COLUMNS:
        raise ValueError("validation_rules.json does not cover the exact 18-column source schema")
    return rules


def read_source(path: Path) -> tuple[list[str], list[dict], str | None]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        headers = list(reader.fieldnames or [])
        header_error = None if tuple(headers) == EXPECTED_COLUMNS else (
            f"expected columns {EXPECTED_COLUMNS}; found {tuple(headers)}"
        )
        rows = []
        for row_number, row in enumerate(reader, start=2):
            rows.append({
                "source_filename": path.name,
                "original_row_number": row_number,
                "values": {column: row.get(column, "") or "" for column in EXPECTED_COLUMNS},
            })
    return headers, rows, header_error


def parse_date(value: str, formats=DATE_FORMATS):
    for fmt in formats:
        try:
            return datetime.strptime(value.strip(), fmt)
        except ValueError:
            pass
    return None


def is_control_free(value: str) -> bool:
    return not any(ord(char) < 32 and char not in "\t" for char in value)


def is_positive_number(value: str) -> bool:
    try:
        return Decimal(value.strip()) > 0
    except (InvalidOperation, ValueError):
        return False


def validate_value(column: str, value: str, rule: dict, source_filename: str) -> tuple[bool, str]:
    stripped = value.strip()
    if not stripped:
        return (False, "required value is blank") if rule["required"] else (True, "")
    kind = rule["kind"]
    if kind in {"text", "identifier"}:
        return (True, "") if is_control_free(value) else (False, "contains a control character")
    if kind == "category":
        return (True, "") if stripped in rule["allowed_values"] else (False, "value is outside the documented raw-value list")
    if kind == "positive_number":
        return (True, "") if is_positive_number(stripped) else (False, "must be numeric and greater than zero")
    if kind == "date":
        parsed = parse_date(stripped, rule.get("date_formats", DATE_FORMATS))
        if parsed is None:
            return False, "date does not match an accepted source format"
        if column == "TXN_DATE":
            match = re.search(r"(\d{4})_(\d{2})", source_filename)
            if match and (parsed.year, parsed.month) != (int(match.group(1)), int(match.group(2))):
                return False, "transaction date is outside the source filename month"
        return True, ""
    if kind == "rejection":
        return (True, "") if REJECTION_PATTERN.fullmatch(stripped) else (False, "must be a non-negative number with optional % or pct suffix")
    return False, f"no validator implemented for rule kind {kind!r}"


def privacy_safe_issue(row: dict, issue_type: str, reason: str) -> dict:
    values = row["values"]
    # Never include PARTY_NAME or MOBILE in generated reports.
    return {
        "source_filename": row["source_filename"],
        "original_row_number": row["original_row_number"],
        "issue_type": issue_type,
        "reason": reason,
        "TXN_NO": values.get("TXN_NO", ""),
        "PARTY_CODE": values.get("PARTY_CODE", ""),
        "TRUCK_NO": values.get("TRUCK_NO", ""),
    }


def write_csv(path: Path, fieldnames: list[str], rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, extrasaction="ignore", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def validate_files(input_dir: Path, output_dir: Path, rules_path: Path = RULES_PATH) -> int:
    rules = load_rules(rules_path)
    files = sorted(input_dir.glob("*.csv"))
    if not files:
        raise FileNotFoundError(f"no CSV files found in {input_dir}")

    results = []
    summaries = []
    flagged = []
    overall_failed = False

    for path in files:
        _headers, rows, header_error = read_source(path)
        file_failed = header_error is not None
        if header_error:
            print(f"FAIL {path.name}: {header_error}")
        for column in EXPECTED_COLUMNS:
            rule = rules["columns"][column]
            missing = 0
            invalid_type = 0
            invalid_business = 0
            invalid_rows = set()
            reasons = set()
            for row in rows:
                value = row["values"][column]
                if not value.strip():
                    missing += 1
                valid, reason = validate_value(column, value, rule, path.name)
                if not valid:
                    invalid_rows.add(row["original_row_number"])
                    reasons.add(reason)
                    if reason == "required value is blank" or rule["kind"] in {"category", "rejection"}:
                        invalid_business += 1
                    else:
                        invalid_type += 1
            failed = bool(invalid_rows) or header_error is not None
            file_failed = file_failed or failed
            overall_failed = overall_failed or failed
            status = "FAIL" if failed else "PASS"
            message = "; ".join(sorted(reasons))
            if not message and missing:
                message = "blank values are present and allowed by the documented source rule"
            results.append({
                "source_filename": path.name,
                "column_name": column,
                "expected_data_type": rule["expected_data_type"],
                "validation_condition": rule["validation_condition"],
                "reason_for_check": rule["reason"],
                "total_rows": len(rows),
                "missing_or_blank_rows": missing,
                "invalid_data_type_rows": invalid_type,
                "invalid_business_value_rows": invalid_business,
                "invalid_row_count": len(invalid_rows),
                "status": status,
                "message": message,
            })
            print(f"{status} {path.name} | {column} | invalid_rows={len(invalid_rows)} | missing={missing}")

        exact_groups = defaultdict(list)
        for row in rows:
            key = tuple(row["values"][column] for column in EXPECTED_COLUMNS)
            exact_groups[key].append(row)
        exact_duplicate_rows = 0
        for group in exact_groups.values():
            if len(group) > 1:
                exact_duplicate_rows += len(group)
                for row in group:
                    flagged.append(privacy_safe_issue(row, "exact_duplicate", f"All {len(group)} rows have identical values across all 18 source columns; retained for review."))

        txn_groups = defaultdict(list)
        for row in rows:
            txn_groups[row["values"]["TXN_NO"].strip()].append(row)
        repeated_candidate_rows = 0
        for txn_no, group in txn_groups.items():
            details = {tuple(row["values"][column] for column in EXPECTED_COLUMNS) for row in group}
            if txn_no and len(group) > 1 and len(details) > 1:
                repeated_candidate_rows += len(group)
                for row in group:
                    flagged.append(privacy_safe_issue(row, "repeated_txn_no_candidate", f"TXN_NO repeats {len(group)} times but source details differ; not classified as a duplicate without review."))

        summaries.append({
            "source_filename": path.name,
            "source_rows": len(rows),
            "loaded_rows": len(rows) if header_error is None else 0,
            "validation_failed": "YES" if file_failed else "NO",
            "exact_duplicate_rows": exact_duplicate_rows,
            "repeated_txn_no_candidate_rows": repeated_candidate_rows,
            "test_rows_classified": 0,
        })

    write_csv(output_dir / "validation_results.csv", ["source_filename", "column_name", "expected_data_type", "validation_condition", "reason_for_check", "total_rows", "missing_or_blank_rows", "invalid_data_type_rows", "invalid_business_value_rows", "invalid_row_count", "status", "message"], results)
    write_csv(output_dir / "duplicate_test_rows.csv", ["source_filename", "original_row_number", "issue_type", "reason", "TXN_NO", "PARTY_CODE", "TRUCK_NO"], flagged)
    write_csv(output_dir / "load_summary.csv", list(summaries[0]), summaries)
    print(f"Wrote {output_dir / 'validation_results.csv'}")
    print(f"Wrote {output_dir / 'duplicate_test_rows.csv'}")
    print(f"Wrote {output_dir / 'load_summary.csv'}")
    print("OVERALL FAIL: at least one hard validation rule failed." if overall_failed else "OVERALL PASS: all hard validation rules passed.")
    return 1 if overall_failed else 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate all HarvestIQ monthly transaction CSV files.")
    parser.add_argument("--input-dir", type=Path, default=DEFAULT_INPUT_DIR)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    parser.add_argument("--rules", type=Path, default=RULES_PATH)
    args = parser.parse_args()
    try:
        return validate_files(args.input_dir, args.output_dir, args.rules)
    except (FileNotFoundError, OSError, ValueError, csv.Error) as exc:
        print(f"FAIL validation setup: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
