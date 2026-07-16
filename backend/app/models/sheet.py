from typing import List, Optional
from pydantic import BaseModel


class Cell(BaseModel):
    """Represents a single cell in a spreadsheet."""

    row: int
    col: int
    value: Optional[str] = None


class Row(BaseModel):
    """Represents a row in a spreadsheet."""

    row_number: int
    cells: List[Optional[str]] = []


class Sheet(BaseModel):
    """Represents a parsed spreadsheet."""

    name: str
    rows: List[Row]
    columns: int
    total_rows: int

    class Config:
        arbitrary_types_allowed = True
