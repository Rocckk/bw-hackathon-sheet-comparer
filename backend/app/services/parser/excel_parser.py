import logging
from pathlib import Path
from openpyxl import load_workbook
from app.models.sheet import Sheet, Row
from app.services.parser.base_parser import BaseParser

logger = logging.getLogger(__name__)


class ExcelParser(BaseParser):
    """Parser for Excel (.xlsx) files using openpyxl."""

    def supports(self, file_path: str) -> bool:
        """Check if file is .xlsx format."""
        return file_path.lower().endswith('.xlsx')

    def parse(self, file_path: str) -> Sheet:
        """Parse Excel file and return Sheet object."""
        try:
            wb = load_workbook(file_path, data_only=True)
            ws = wb.active

            if ws is None:
                raise ValueError("No active worksheet found in Excel file")

            rows = []
            max_col = 0

            for row_idx, row in enumerate(ws.iter_rows(values_only=True), 1):
                if row:
                    max_col = max(max_col, len(row))
                    # Convert all cells to strings, preserve None as empty
                    cells = [str(cell).strip() if cell is not None else "" for cell in row]
                    rows.append(Row(row_number=row_idx, cells=cells))

            sheet = Sheet(
                name=ws.title or "Sheet1",
                rows=rows,
                columns=max_col,
                total_rows=len(rows),
            )

            logger.info(f"Parsed Excel file: {len(rows)} rows, {max_col} columns")
            return sheet

        except Exception as e:
            logger.error(f"Error parsing Excel file: {e}")
            raise ValueError(f"Failed to parse Excel file: {str(e)}")
