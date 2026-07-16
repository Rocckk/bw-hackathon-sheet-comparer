"""Tests for file parsers."""
import pytest
import tempfile
from pathlib import Path
from openpyxl import Workbook
import csv

from app.services.parser.parser_manager import ParserManager
from app.services.parser.excel_parser import ExcelParser
from app.services.parser.csv_parser import CSVParser


@pytest.fixture
def temp_dir():
    """Create temporary directory for test files."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield Path(tmpdir)


@pytest.fixture
def sample_excel_file(temp_dir):
    """Create sample Excel file for testing."""
    file_path = temp_dir / "test.xlsx"
    wb = Workbook()
    ws = wb.active

    # Add test data
    ws["A1"] = "Name"
    ws["B1"] = "Score"
    ws["C1"] = "Status"
    ws["A2"] = "Test A"
    ws["B2"] = 95
    ws["C2"] = "PASS"
    ws["A3"] = "Test B"
    ws["B3"] = 87
    ws["C3"] = "PASS"

    wb.save(file_path)
    return str(file_path)


@pytest.fixture
def sample_csv_file(temp_dir):
    """Create sample CSV file for testing."""
    file_path = temp_dir / "test.csv"

    with open(file_path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Name", "Score", "Status"])
        writer.writerow(["Test A", "95", "PASS"])
        writer.writerow(["Test B", "87", "PASS"])

    return str(file_path)


def test_excel_parser(sample_excel_file):
    """Test Excel parser."""
    parser = ExcelParser()
    sheet = parser.parse(sample_excel_file)

    assert sheet.name == "Sheet"
    assert sheet.total_rows == 3
    assert sheet.columns >= 3
    assert len(sheet.rows) == 3
    assert "Name" in sheet.rows[0].cells


def test_csv_parser(sample_csv_file):
    """Test CSV parser."""
    parser = CSVParser()
    sheet = parser.parse(sample_csv_file)

    assert sheet.name == "CSV"
    assert sheet.total_rows == 3
    assert len(sheet.rows) == 3
    assert "Name" in sheet.rows[0].cells


def test_parser_manager_excel(sample_excel_file):
    """Test ParserManager with Excel."""
    manager = ParserManager()
    sheet = manager.parse(sample_excel_file)
    assert sheet.total_rows == 3


def test_parser_manager_csv(sample_csv_file):
    """Test ParserManager with CSV."""
    manager = ParserManager()
    sheet = manager.parse(sample_csv_file)
    assert sheet.total_rows == 3


def test_parser_manager_unsupported_format(temp_dir):
    """Test ParserManager rejects unsupported formats."""
    file_path = temp_dir / "test.txt"
    file_path.write_text("test")

    manager = ParserManager()
    with pytest.raises(ValueError):
        manager.parse(str(file_path))


def test_supported_formats():
    """Test getting supported formats."""
    manager = ParserManager()
    formats = manager.get_supported_formats()
    assert ".xlsx" in formats
    assert ".csv" in formats
    assert ".ods" in formats
