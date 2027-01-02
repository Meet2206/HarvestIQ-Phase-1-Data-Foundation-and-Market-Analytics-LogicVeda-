#!/usr/bin/env python3
"""Non-sensitive clean-machine smoke test for the Week 4 Task 2 builder."""

from __future__ import annotations

import csv
import importlib.util
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
BUILDER = ROOT / "Week 4" / "task 2" / "build_task2.py"
SOURCE_COLUMNS = (
    "TXN_NO", "TXN_DATE", "TYPE", "PARTY_CODE", "PARTY_NAME", "MOBILE",
    "VILLAGE", "VARIETY", "GRADE", "QTY", "UNIT", "RATE", "AMOUNT",
    "MARKET", "PAY_DATE", "REMARKS", "REJECT_PCT", "TRUCK_NO",
)


def load_builder():
    spec = importlib.util.spec_from_file_location("task2_builder", BUILDER)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot load {BUILDER}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main() -> None:
    builder = load_builder()
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        input_dir = root / "input"
        output_dir = root / "output"
        input_dir.mkdir()
        source = input_dir / "KFA_trades_2026_01.csv"
        rows = [
            {
                "TXN_NO": "SMOKE001", "TXN_DATE": "2026-01-02", "TYPE": "PUR",
                "PARTY_CODE": "P1", "PARTY_NAME": "Fixture Party", "MOBILE": "",
                "VILLAGE": "Fixture Village", "VARIETY": "Nati", "GRADE": "A",
                "QTY": "10", "UNIT": "Qtl", "RATE": "100", "AMOUNT": "1000",
                "MARKET": "Kolar yard", "PAY_DATE": "04-01-2026", "REMARKS": "",
                "REJECT_PCT": "5%", "TRUCK_NO": "",
            },
            {
                "TXN_NO": "SMOKE002", "TXN_DATE": "02/01/26", "TYPE": "Purchase",
                "PARTY_CODE": "P2", "PARTY_NAME": "Fixture Party 2", "MOBILE": "",
                "VILLAGE": "Fixture Village 2", "VARIETY": "Hybrid", "GRADE": "B",
                "QTY": "20", "UNIT": "Crates", "RATE": "50", "AMOUNT": "1000",
                "MARKET": "", "PAY_DATE": "", "REMARKS": "", "REJECT_PCT": "2", "TRUCK_NO": "",
            },
        ]
        with source.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=SOURCE_COLUMNS)
            writer.writeheader()
            writer.writerows(rows)
        summary = builder.build(input_dir, output_dir, None)
        assert summary["source_rows"] == 2, summary
        assert summary["clean_rows"] == 2, summary
        assert summary["quarantined_rows"] == 0, summary
        assert (output_dir / "data_quality_report.md").exists()
    print("Task 3 smoke test passed")


if __name__ == "__main__":
    main()
