import csv
import json
import tempfile
import unittest
from pathlib import Path

from build_task2 import build, parse_date


class Task2Tests(unittest.TestCase):
    def test_all_supported_date_formats(self):
        for value in ("2026-01-02", "02-01-2026", "02-01-26", "02-Jan-26", "02-Jan-2026", "02/01/2026", "02/01/26"):
            self.assertIsNotNone(parse_date(value)[0])

    def test_build_reconciles_all_rows_and_preserves_crates(self):
        root = Path(__file__).resolve().parents[2]
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "reports"
            summary = build(root / "KFA_tomato_trades_Dec25_Nov26", output, None)
            self.assertEqual(summary["source_rows"], summary["clean_rows"] + summary["quarantined_rows"])
            self.assertEqual(summary["source_rows"], 6173)
            with (output / "clean_transactions.csv").open(newline="") as handle:
                rows = list(csv.DictReader(handle))
            self.assertTrue(any(row["quantity_unit"] == "Crates" and row["gross_quantity_kg"] == "" for row in rows))
            self.assertEqual(json.loads((output / "summary.json").read_text())["source_files"], 12)


if __name__ == "__main__":
    unittest.main()
