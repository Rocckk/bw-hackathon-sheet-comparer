from typing import List, Optional, Dict, Any
from enum import Enum
from pydantic import BaseModel


class ChangeType(str, Enum):
    """Types of changes between two cells."""

    ADDED = "added"
    REMOVED = "removed"
    MODIFIED = "modified"
    UNCHANGED = "unchanged"


class CellChange(BaseModel):
    """Represents a change in a single cell."""

    col: int
    col_name: Optional[str] = None
    before: Optional[str] = None
    after: Optional[str] = None
    change_type: ChangeType


class RowDiff(BaseModel):
    """Represents differences in a row."""

    row_number: int
    row_status: str  # "matched", "inserted", "deleted"
    cells: List[CellChange]
    change_count: int = 0


class DiffStats(BaseModel):
    """Statistics about the diff."""

    total_rows: int
    matched_rows: int
    inserted_rows: int
    deleted_rows: int
    total_changes: int
    changed_rows: int
    percent_changed: float


class DiffResult(BaseModel):
    """Complete result of comparing two spreadsheets."""

    sheet1_name: str
    sheet2_name: str
    rows: List[RowDiff]
    stats: DiffStats
    comparison_timestamp: str
