"""Student Grade Calculator.

Reads student records from a CSV or Excel (.xlsx) file, validates the grades,
calculates Total and Percentage, and writes a formatted Excel report named
``<OriginalFileName>_Complete.xlsx`` next to the original file.

Usage:
    python student_grade_calculator.py path/to/students.csv
"""

import argparse
import csv
import math
import sys
from dataclasses import dataclass, field
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

# --------------------------------------------------------------------------
# Constants
# --------------------------------------------------------------------------
NUM_SUBJECTS = 5
MAX_SCORE = 100
MAX_TOTAL = MAX_SCORE * NUM_SUBJECTS
PASS_PERCENTAGE = 60
REQUIRED_COLUMNS = ["Student Name", "Student Code"] + [
    f"Subject {i}" for i in range(1, NUM_SUBJECTS + 1)
]
EXTRA_HEADERS = ["Total", "Percentage", "Notes"]
SUPPORTED_EXTENSIONS = {".csv", ".xlsx"}

# Row colours (light tones so black text stays readable).
FILLS = {
    "purple": PatternFill("solid", start_color="D9B3FF", end_color="D9B3FF"),
    "orange": PatternFill("solid", start_color="FFB366", end_color="FFB366"),
    "blue": PatternFill("solid", start_color="9DC3E6", end_color="9DC3E6"),
    "yellow": PatternFill("solid", start_color="FFF176", end_color="FFF176"),
    "red": PatternFill("solid", start_color="FF9999", end_color="FF9999"),
}


class GradeCalculatorError(Exception):
    """Raised for problems the user should see as a plain error message."""


@dataclass
class StudentResult:
    """Outcome of processing a single student row."""

    values: list                      # original cells (valid grades converted to numbers)
    total: float | None = None
    percentage: float | None = None
    notes: list = field(default_factory=list)
    color: str | None = None          # key into FILLS, or None for no highlight


# --------------------------------------------------------------------------
# Reading input
# --------------------------------------------------------------------------
def _read_csv(path: Path) -> list[list]:
    """Read a CSV file, trying common encodings (UTF-8 with BOM first)."""
    for encoding in ("utf-8-sig", "cp1256", "cp1252"):
        try:
            with open(path, newline="", encoding=encoding) as f:
                return [row for row in csv.reader(f)]
        except UnicodeDecodeError:
            continue
    raise GradeCalculatorError("Could not decode the CSV file (unknown text encoding).")


def _read_xlsx(path: Path) -> list[list]:
    """Read the first worksheet of an .xlsx file as a list of rows."""
    wb = load_workbook(path, read_only=True, data_only=True)
    try:
        ws = wb.worksheets[0]
        return [list(row) for row in ws.iter_rows(values_only=True)]
    finally:
        wb.close()


def read_input_file(path: Path) -> list[list]:
    """Load raw rows (header included) from a CSV or XLSX file."""
    if not path.is_file():
        raise GradeCalculatorError(f"File not found: {path}")
    ext = path.suffix.lower()
    if ext not in SUPPORTED_EXTENSIONS:
        raise GradeCalculatorError(
            f"Unsupported file type '{ext}'. Please use a .csv or .xlsx file."
        )
    try:
        rows = _read_csv(path) if ext == ".csv" else _read_xlsx(path)
    except GradeCalculatorError:
        raise
    except PermissionError:
        raise GradeCalculatorError(f"Permission denied reading '{path.name}'. Is it open elsewhere?")
    except Exception as exc:  # corrupt workbook, malformed CSV, ...
        raise GradeCalculatorError(f"Could not read '{path.name}': {exc}")
    return rows


def validate_structure(rows: list[list]) -> tuple[list, list[list]]:
    """Check the header row and return (headers, data_rows).

    Columns are matched by position. Fewer than 7 columns is an error;
    differing header names only produce a warning. Fully blank rows are
    skipped; short rows are padded so every row has the full width.
    """
    if not rows:
        raise GradeCalculatorError("The input file is empty.")

    headers = list(rows[0])
    # Trim trailing empty header cells (common in Excel files).
    while headers and (headers[-1] is None or str(headers[-1]).strip() == ""):
        headers.pop()

    if len(headers) < len(REQUIRED_COLUMNS):
        raise GradeCalculatorError(
            f"The file has {len(headers)} column(s) but at least {len(REQUIRED_COLUMNS)} are "
            f"required, in this order: {', '.join(REQUIRED_COLUMNS)}."
        )

    for expected, actual in zip(REQUIRED_COLUMNS, headers):
        if str(actual).strip().lower() != expected.lower():
            print(f"Warning: expected column '{expected}' but found '{actual}'. "
                  "Columns are matched by position.")

    width = len(headers)
    data = []
    for row in rows[1:]:
        row = list(row) + [None] * (width - len(row))   # pad short rows
        row = row[:width]
        if all(is_blank(c) for c in row):
            continue                                    # skip empty lines
        data.append(row)
    return [str(h).strip() for h in headers], data


# --------------------------------------------------------------------------
# Validation and calculation
# --------------------------------------------------------------------------
def is_blank(value) -> bool:
    """True for None, empty or whitespace-only values."""
    return value is None or (isinstance(value, str) and value.strip() == "")


def parse_grade(value) -> tuple[str, float | None]:
    """Classify a raw grade cell.

    Returns (status, number) where status is one of:
    'ok', 'missing', 'invalid', 'negative', 'exceeds'.
    Numeric text such as ' 45.5 ' is converted; other text is 'invalid'.
    """
    if is_blank(value):
        return "missing", None
    if isinstance(value, bool):                 # True/False are not grades
        return "invalid", None
    if isinstance(value, (int, float)):
        number = float(value)
    else:
        try:
            number = float(str(value).strip())
        except ValueError:
            return "invalid", None
    if math.isnan(number) or math.isinf(number):  # 'nan' / 'inf' strings
        return "invalid", None
    if number < 0:
        return "negative", number
    if number > MAX_SCORE:
        return "exceeds", number
    return "ok", number


def _clean_number(n: float):
    """Show whole numbers as int (45.0 -> 45), others rounded to 2 decimals."""
    n = round(n, 2)
    return int(n) if n == int(n) else n


def process_student(row: list, subject_names: list[str]) -> StudentResult:
    """Validate one student row, compute Total/Percentage and choose row colour."""
    values = list(row)
    result = StudentResult(values=values)

    # --- A. Missing identification (does not block calculations) ---
    no_name, no_code = is_blank(row[0]), is_blank(row[1])
    if no_name and no_code:
        result.notes.append("Missing Student Name and Student Code")
    elif no_name:
        result.notes.append("Missing Student Name")
    elif no_code:
        result.notes.append("Missing Student Code")

    # --- B-E. Classify every subject grade; collect all problems ---
    problems = {"missing": [], "invalid": [], "negative": [], "exceeds": []}
    grades = []
    for i in range(NUM_SUBJECTS):
        col = 2 + i
        status, number = parse_grade(row[col])
        if status == "ok":
            grades.append(number)
            values[col] = _clean_number(number)   # store as a real number
        else:
            problems[status].append(subject_names[i])

    if problems["missing"]:
        result.notes.append("Missing grade: " + ", ".join(problems["missing"]))
    if problems["exceeds"]:
        result.notes.append(f"Grade exceeds {MAX_SCORE}: " + ", ".join(problems["exceeds"]))
    if problems["negative"]:
        result.notes.append("Negative grade: " + ", ".join(problems["negative"]))
    if problems["invalid"]:
        result.notes.append("Invalid non-numeric grade: " + ", ".join(problems["invalid"]))

    # --- Totals only when all five grades are valid ---
    failed = False
    if len(grades) == NUM_SUBJECTS:
        total = sum(grades)
        result.total = _clean_number(total)
        result.percentage = round(total / MAX_TOTAL * 100, 2)
        if result.percentage < PASS_PERCENTAGE:
            failed = True
            result.notes.append(f"Failed (below {PASS_PERCENTAGE}%)")

    # --- Row colour by priority (highest first) ---
    if no_name or no_code:
        result.color = "purple"
    elif problems["negative"] or problems["invalid"]:
        result.color = "orange"
    elif problems["exceeds"]:
        result.color = "blue"
    elif problems["missing"]:
        result.color = "yellow"
    elif failed:
        result.color = "red"
    return result


# --------------------------------------------------------------------------
# Writing output
# --------------------------------------------------------------------------
def build_output_path(input_path: Path) -> Path:
    """Return '<name>_Complete.xlsx' beside the input, never overwriting a file."""
    candidate = input_path.with_name(f"{input_path.stem}_Complete.xlsx")
    counter = 1
    while candidate.exists():
        candidate = input_path.with_name(f"{input_path.stem}_Complete ({counter}).xlsx")
        counter += 1
    return candidate


def write_report(headers: list[str], results: list[StudentResult], output_path: Path) -> None:
    """Write the formatted Excel report."""
    wb = Workbook()
    ws = wb.active
    ws.title = "Grades"

    all_headers = headers + EXTRA_HEADERS
    ws.append(all_headers)
    for result in results:
        ws.append(result.values + [result.total, result.percentage, "; ".join(result.notes)])

    # Bold headers.
    for cell in ws[1]:
        cell.font = Font(bold=True)
        cell.alignment = Alignment(horizontal="center", vertical="center")

    # Row highlighting across the entire row (original + added columns).
    pct_col = len(headers) + 2
    for row_idx, result in enumerate(results, start=2):
        if result.color:
            for cell in ws[row_idx]:
                cell.fill = FILLS[result.color]
        ws.cell(row=row_idx, column=pct_col).number_format = "0.00"

    # Column widths based on the longest cell (bounded for readability).
    for col_idx, column in enumerate(ws.columns, start=1):
        longest = max(len(str(c.value)) if c.value is not None else 0 for c in column)
        ws.column_dimensions[get_column_letter(col_idx)].width = min(max(longest + 3, 12), 70)

    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions          # AutoFilter over the whole range

    try:
        wb.save(output_path)
    except PermissionError:
        raise GradeCalculatorError(f"Permission denied writing '{output_path}'. Is it open in Excel?")
    except OSError as exc:
        raise GradeCalculatorError(f"Could not save '{output_path}': {exc}")


# --------------------------------------------------------------------------
# Entry point
# --------------------------------------------------------------------------
def process_file(input_path: Path) -> Path:
    """Run the full pipeline and return the output file path."""
    rows = read_input_file(input_path)
    headers, data = validate_structure(rows)
    subject_names = headers[2:2 + NUM_SUBJECTS]
    results = [process_student(row, subject_names) for row in data]
    output_path = build_output_path(input_path)
    write_report(headers, results, output_path)
    return output_path


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Student Grade Calculator")
    parser.add_argument("file", help="Path to a .csv or .xlsx file of student records")
    args = parser.parse_args(argv)

    try:
        output = process_file(Path(args.file).expanduser().resolve())
    except GradeCalculatorError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    print(f"Report created: {output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
