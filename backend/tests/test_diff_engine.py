"""Tests for diff engine."""
import pytest
from app.models.sheet import Sheet, Row
from app.models.diff import ChangeType
from app.services.diff.engine import DiffEngine


@pytest.fixture
def sample_sheet1():
    """Create sample sheet 1."""
    return Sheet(
        name="Sheet1",
        rows=[
            Row(row_number=1, cells=["Name", "Score", "Status"]),
            Row(row_number=2, cells=["Test A", "95", "PASS"]),
            Row(row_number=3, cells=["Test B", "87", "PASS"]),
            Row(row_number=4, cells=["Test C", "92", "PASS"]),
        ],
        columns=3,
        total_rows=4,
    )


@pytest.fixture
def sample_sheet2():
    """Create sample sheet 2 with changes."""
    return Sheet(
        name="Sheet2",
        rows=[
            Row(row_number=1, cells=["Name", "Score", "Status"]),
            Row(row_number=2, cells=["Test A", "98", "PASS"]),  # Modified
            Row(row_number=3, cells=["Test B", "87", "PASS"]),  # Unchanged
            Row(row_number=4, cells=["Test D", "91", "PASS"]),  # New test
        ],
        columns=3,
        total_rows=4,
    )


def test_diff_engine_basic(sample_sheet1, sample_sheet2):
    """Test basic diff functionality."""
    engine = DiffEngine()
    result = engine.compare(sample_sheet1, sample_sheet2)

    assert result.sheet1_name == "Sheet1"
    assert result.sheet2_name == "Sheet2"
    assert result.stats.total_rows > 0
    assert len(result.rows) > 0


def test_diff_engine_unchanged_rows(sample_sheet1):
    """Test diff with identical sheets."""
    engine = DiffEngine()
    result = engine.compare(sample_sheet1, sample_sheet1)

    assert result.stats.total_changes == 0
    assert result.stats.percent_changed == 0.0


def test_diff_engine_detects_modifications(sample_sheet1, sample_sheet2):
    """Test that diff detects modified cells."""
    engine = DiffEngine()
    result = engine.compare(sample_sheet1, sample_sheet2)

    # Should have at least one modified cell (Test A score changed from 95 to 98)
    modified_cells = [
        c for row in result.rows for c in row.cells
        if c.change_type == ChangeType.MODIFIED
    ]
    assert len(modified_cells) > 0


def test_diff_engine_statistics(sample_sheet1, sample_sheet2):
    """Test diff statistics calculation."""
    engine = DiffEngine()
    result = engine.compare(sample_sheet1, sample_sheet2)

    assert result.stats.matched_rows >= 0
    assert result.stats.inserted_rows >= 0
    assert result.stats.deleted_rows >= 0
    assert result.stats.total_changes >= 0


def test_row_similarity():
    """Test row similarity calculation."""
    engine = DiffEngine()

    row1 = Row(row_number=1, cells=["A", "B", "C"])
    row2 = Row(row_number=2, cells=["A", "B", "C"])
    row3 = Row(row_number=3, cells=["X", "Y", "Z"])

    sim1 = engine._calculate_row_similarity(row1, row2)
    sim2 = engine._calculate_row_similarity(row1, row3)

    assert sim1 > sim2  # Identical rows should have higher similarity
    assert sim1 == 1.0  # Identical rows should have perfect similarity


def test_cell_diff():
    """Test cell diffing."""
    engine = DiffEngine()

    row1 = Row(row_number=1, cells=["A", "B", "C"])
    row2 = Row(row_number=2, cells=["A", "X", ""])

    cell_diffs = engine._diff_cells(row1, row2)

    assert len(cell_diffs) == 3
    assert cell_diffs[0].change_type == ChangeType.UNCHANGED  # A = A
    assert cell_diffs[1].change_type == ChangeType.MODIFIED  # B != X
    assert cell_diffs[2].change_type == ChangeType.REMOVED  # C deleted
