import tempfile
import unittest
from pathlib import Path

from openpyxl import Workbook, load_workbook

import independent_grade_processor as calculator


class IndependentGradeProcessorTests(unittest.TestCase):
    def test_numeric_strings_and_missing_identity(self):
        record = ["", "S1", "45", "45.5", "80", "90", "100"]
        result = calculator.process_record(record, calculator.REQUIRED_HEADERS[2:])
        self.assertEqual(result["total"], 360.5)
        self.assertAlmostEqual(result["percentage"], 72.1)
        self.assertEqual(result["color"], "Purple")
        self.assertIn("Missing Student Name", result["notes"])

    def test_priority_and_all_notes(self):
        record = ["", "S2", "120", "", "80", "75", "88"]
        result = calculator.process_record(record, calculator.REQUIRED_HEADERS[2:])
        self.assertIsNone(result["total"])
        self.assertIsNone(result["percentage"])
        self.assertEqual(result["color"], "Purple")
        self.assertIn("Missing Student Name", result["notes"])
        self.assertIn("Missing grade", result["notes"])
        self.assertIn("Grade exceeds 100", result["notes"])

    def test_negative_and_invalid_are_orange(self):
        negative = ["A", "S3", -5, 50, 50, 50, 50]
        invalid = ["B", "S4", "ABC", 50, 50, 50, 50]
        self.assertEqual(
            calculator.process_record(
                negative, calculator.REQUIRED_HEADERS[2:]
            )["color"],
            "Orange",
        )
        self.assertEqual(
            calculator.process_record(
                invalid, calculator.REQUIRED_HEADERS[2:]
            )["color"],
            "Orange",
        )

    def test_csv_processing_creates_excel_report(self):
        with tempfile.TemporaryDirectory() as directory:
            input_path = Path(directory) / "grades.csv"
            input_path.write_text(
                "Student Name,Student Code,Subject 1,Subject 2,Subject 3,"
                "Subject 4,Subject 5\n"
                "A,1,90,85,78,92,88\n"
                "B,2,50,55,60,58,57\n",
                encoding="utf-8",
            )

            output_path = calculator.process_file(input_path)
            self.assertEqual(output_path.name, "grades_Complete.xlsx")
            self.assertTrue(output_path.exists())

            workbook = load_workbook(output_path)
            worksheet = workbook.active
            self.assertEqual(worksheet["J1"].value, "Notes")
            self.assertEqual(worksheet["H2"].value, 433)
            self.assertEqual(worksheet.auto_filter.ref, worksheet.dimensions)
            workbook.close()

    def test_missing_required_column_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            input_path = Path(directory) / "invalid.csv"
            input_path.write_text(
                "Student Name,Student Code,Subject 1,Subject 2,Subject 3,"
                "Subject 4\n",
                encoding="utf-8",
            )
            with self.assertRaises(calculator.InputDataError):
                calculator.read_table(input_path)


if __name__ == "__main__":
    unittest.main()
