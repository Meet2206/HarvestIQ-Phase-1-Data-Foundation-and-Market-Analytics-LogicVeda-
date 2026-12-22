import csv
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from validate_transactions import EXPECTED_COLUMNS, load_rules, validate_files


class ValidationContractTests(unittest.TestCase):
    def test_rules_cover_every_source_column(self):
        rules = load_rules()
        self.assertEqual(tuple(rules["columns"]), EXPECTED_COLUMNS)
        self.assertEqual(len(rules["columns"]), 18)

    def test_all_source_files_run_and_emit_results(self):
        source = Path(__file__).resolve().parent.parent / "KFA_tomato_trades_Dec25_Nov26"
        with tempfile.TemporaryDirectory() as temp:
            code = validate_files(source, Path(temp))
            self.assertEqual(code, 0)
            with (Path(temp) / "validation_results.csv").open(newline="", encoding="utf-8") as handle:
                rows = list(csv.DictReader(handle))
            self.assertEqual(len(rows), 12 * 18)
            self.assertTrue(all(row["status"] == "PASS" for row in rows))

    def test_missing_required_value_fails(self):
        with tempfile.TemporaryDirectory() as temp:
            input_dir = Path(temp) / "input"
            output_dir = Path(temp) / "output"
            input_dir.mkdir()
            row = {column: "1" for column in EXPECTED_COLUMNS}
            row.update({"TXN_NO": "KFTEST", "TXN_DATE": "", "TYPE": "Buy", "QTY": "1", "UNIT": "Kg", "RATE": "10", "AMOUNT": "10", "VARIETY": "Nati", "GRADE": "A", "PARTY_NAME": "x"})
            with (input_dir / "KFA_trades_2026_01.csv").open("w", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(handle, fieldnames=EXPECTED_COLUMNS)
                writer.writeheader()
                writer.writerow(row)
            self.assertEqual(validate_files(input_dir, output_dir), 1)


if __name__ == "__main__":
    unittest.main()
