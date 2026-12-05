"""Independent Student Grade Calculator implementation.

Run with:
    python independent_grade_processor.py path/to/students.csv
"""

import argparse
import csv
import math
import sys
from pathlib import Path
from typing import Iterable, Optional

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter


REQUIRED_HEADERS = [
    "Student Name",
    "Student Code",
    "Subject 1",
    "Subject 2",
    "Subject 3",
    "Subject 4",
    "Subject 5",
]
RESULT_HEADERS = ["Total", "Percentage", "Notes"]
MAX_SUBJECT_SCORE = 100.0
MAX_TOTAL_SCORE = 500.0
PASS_PERCENTAGE = 60.0

ROW_FILLS = {
    "Purple": PatternFill("solid", fgColor="D9B3FF"),
    "Orange": PatternFill("solid", fgColor="FFB366"),
    "Blue": PatternFill("solid", fgColor="9DC3E6"),
    "Yellow": PatternFill("solid", fgColor="FFF176"),
    "Red": PatternFill("solid", fgColor="FF9999"),
}


class InputDataError(Exception):
    """Raised when an input file cannot be read or validated."""


def is_empty(value) -> bool:
    return value is None or (isinstance(value, str) and value.strip() == "")


def read_table(input_path: Path) -> tuple[list[str], list[list]]:
    """Read CSV or XLSX input and return the original headers and records."""
    if not input_path.is_file():
        raise InputDataError(f"File not found: {input_path}")

    extension = input_path.suffix.lower()
    if extension == ".csv":
        for encoding in ("utf-8-sig", "utf-8", "cp1256", "cp1252"):
            try:
                with input_path.open("r", newline="", encoding=encoding) as source:
                    rows = list(csv.reader(source))
                break
            except UnicodeDecodeError:
                continue
        else:
            raise InputDataError("Could not decode the CSV file.")
    elif extension == ".xlsx":
        try:
            workbook = load_workbook(input_path, read_only=True, data_only=True)
            try:
                worksheet = workbook.active
                rows = [list(row) for row in worksheet.iter_rows(values_only=True)]
            finally:
                workbook.close()
        except Exception as exc:
            raise InputDataError(f"Could not read Excel file '{input_path.name}': {exc}")
    else:
        raise InputDataError("Unsupported file type. Please select a CSV or XLSX file.")

    if not rows:
        raise InputDataError("The input file is empty.")

    headers = [str(value).strip() if value is not None else "" for value in rows[0]]
    validate_headers(headers)

    records = []
    for raw_row in rows[1:]:
        row = list(raw_row)
        if len(row) < len(headers):
            row.extend([None] * (len(headers) - len(row)))
        elif len(row) > len(headers):
            row = row[:len(headers)]
        if not all(is_empty(value) for value in row):
            records.append(row)

    return headers, records


def validate_headers(headers: list[str]) -> None:
    """Require the seven specified columns to exist in the specified order."""
    if len(headers) < len(REQUIRED_HEADERS):
        raise InputDataError(
            "Invalid file structure. The required columns are: "
            + ", ".join(REQUIRED_HEADERS)
        )

    mismatches = []
    for index, required in enumerate(REQUIRED_HEADERS):
        if headers[index].lower() != required.lower():
            mismatches.append(
                f"column {index + 1} should be '{required}', found '{headers[index]}'"
            )
    if mismatches:
        raise InputDataError("Invalid file structure: " + "; ".join(mismatches) + ".")


def parse_grade(value) -> tuple[str, Optional[float]]:
    """Convert a grade and classify it as valid, missing, or invalid."""
    if is_empty(value):
        return "missing", None
    if isinstance(value, bool):
        return "invalid", None

    try:
        number = float(str(value).strip())
    except (TypeError, ValueError):
        return "invalid", None

    if not math.isfinite(number):
        return "invalid", None
    if number < 0:
        return "negative", number
    if number > MAX_SUBJECT_SCORE:
        return "exceeds", number
    return "valid", number


def display_number(number: float):
    rounded = round(number, 2)
    return int(rounded) if rounded.is_integer() else rounded


def process_record(row: list, subject_headers: Iterable[str]) -> dict:
    """Calculate one student result and determine Notes and row color."""
    subjects = list(subject_headers)
    original_values = list(row)
    notes = []

    missing_name = is_empty(row[0])
    missing_code = is_empty(row[1])
    if missing_name and missing_code:
        notes.append("Missing Student Name and Student Code")
    elif missing_name:
        notes.append("Missing Student Name")
    elif missing_code:
        notes.append("Missing Student Code")

    problem_subjects = {
        "missing": [],
        "invalid": [],
        "negative": [],
        "exceeds": [],
    }
    valid_grades = []

    for index, subject_name in enumerate(subjects):
        status, number = parse_grade(row[index + 2])
        if status == "valid":
            valid_grades.append(number)
            original_values[index + 2] = display_number(number)
        else:
            problem_subjects[status].append(subject_name)

    if problem_subjects["missing"]:
        notes.append("Missing grade: " + ", ".join(problem_subjects["missing"]))
    if problem_subjects["invalid"]:
        notes.append(
            "Invalid non-numeric grade: " + ", ".join(problem_subjects["invalid"])
        )
    if problem_subjects["negative"]:
        notes.append("Negative grade: " + ", ".join(problem_subjects["negative"]))
    if problem_subjects["exceeds"]:
        notes.append(
            f"Grade exceeds {int(MAX_SUBJECT_SCORE)}: "
            + ", ".join(problem_subjects["exceeds"])
        )

    total = None
    percentage = None
    failing = False
    if len(valid_grades) == len(subjects):
        total = display_number(sum(valid_grades))
        percentage = round(sum(valid_grades) / MAX_TOTAL_SCORE * 100, 2)
        if percentage < PASS_PERCENTAGE:
            failing = True
            notes.append("Failed (below 60%)")

    if missing_name or missing_code:
        color = "Purple"
    elif problem_subjects["negative"] or problem_subjects["invalid"]:
        color = "Orange"
    elif problem_subjects["exceeds"]:
        color = "Blue"
    elif problem_subjects["missing"]:
        color = "Yellow"
    elif failing:
        color = "Red"
    else:
        color = None

    return {
        "values": original_values,
        "total": total,
        "percentage": percentage,
        "notes": "; ".join(notes),
        "color": color,
    }


def build_output_path(input_path: Path) -> Path:
    """Create a report name beside the input without overwriting the source."""
    output = input_path.with_name(input_path.stem + "_Complete.xlsx")
    sequence = 1
    while output.exists():
        output = input_path.with_name(
            f"{input_path.stem}_Complete ({sequence}).xlsx"
        )
        sequence += 1
    return output


def write_report(
    headers: list[str],
    processed_records: list[dict],
    output_path: Path,
) -> None:
    """Write a professionally formatted, filterable Excel report."""
    workbook = Workbook()
    worksheet = workbook.active
    worksheet.title = "Student Grades"

    worksheet.append(headers + RESULT_HEADERS)
    for record in processed_records:
        worksheet.append(
            record["values"] + [record["total"], record["percentage"], record["notes"]]
        )

    for cell in worksheet[1]:
        cell.font = Font(bold=True)
        cell.alignment = Alignment(horizontal="center", vertical="center")

    percentage_column = len(headers) + 2
    for excel_row, record in enumerate(processed_records, start=2):
        if record["color"]:
            row_fill = ROW_FILLS[record["color"]]
            for cell in worksheet[excel_row]:
                cell.fill = row_fill
        worksheet.cell(excel_row, percentage_column).number_format = "0.00"

    for column_index, column in enumerate(worksheet.columns, start=1):
        longest = max(
            len(str(cell.value)) if cell.value is not None else 0
            for cell in column
        )
        worksheet.column_dimensions[get_column_letter(column_index)].width = min(
            max(longest + 3, 12),
            70,
        )

    worksheet.freeze_panes = "A2"
    worksheet.auto_filter.ref = worksheet.dimensions

    try:
        workbook.save(output_path)
    except PermissionError:
        raise InputDataError(
            f"Permission denied writing '{output_path}'. Close the file if it is open."
        )
    except OSError as exc:
        raise InputDataError(f"Could not save '{output_path}': {exc}")


def process_file(input_path: Path) -> Path:
    """Execute the complete input-to-report pipeline."""
    headers, records = read_table(input_path)
    subject_headers = REQUIRED_HEADERS[2:]
    processed = [process_record(row, subject_headers) for row in records]
    output_path = build_output_path(input_path)
    write_report(headers, processed, output_path)
    return output_path


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Validate student grades and generate a formatted Excel report."
    )
    parser.add_argument("input_file", help="Path to a CSV or XLSX student grade file")
    arguments = parser.parse_args(argv)

    try:
        output_path = process_file(Path(arguments.input_file).expanduser().resolve())
    except InputDataError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print(f"Report created: {output_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
