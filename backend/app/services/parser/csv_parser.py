import logging
import csv
from pathlib import Path
from app.models.sheet import Sheet, Row
from app.services.parser.base_parser import BaseParser

logger = logging.getLogger(__name__)


class CSVParser(BaseParser):
    """Parser for CSV files."""

    def supports(self, file_path: str) -> bool:
        """Check if file is .csv format."""
        return file_path.lower().endswith('.csv')

    def parse(self, file_path: str) -> Sheet:
        """Parse CSV file and return Sheet object."""
        try:
            rows = []
            max_col = 0

            # Try to detect encoding
            encodings = ['utf-8', 'latin-1', 'iso-8859-1', 'cp1252']
            df = None

            for encoding in encodings:
                try:
                    with open(file_path, 'r', encoding=encoding) as f:
                        reader = csv.reader(f)
                        for row_idx, row in enumerate(reader, 1):
                            if row:
                                max_col = max(max_col, len(row))
                                # Convert cells to strings, preserve empty
                                cells = [str(cell).strip() if cell else "" for cell in row]
                                rows.append(Row(row_number=row_idx, cells=cells))
                    break
                except (UnicodeDecodeError, UnicodeError):
                    continue

            if not rows:
                raise ValueError("Could not parse CSV file with any encoding")

            sheet = Sheet(
                name="CSV",
                rows=rows,
                columns=max_col,
                total_rows=len(rows),
            )

            logger.info(f"Parsed CSV file: {len(rows)} rows, {max_col} columns")
            return sheet

        except Exception as e:
            logger.error(f"Error parsing CSV file: {e}")
            raise ValueError(f"Failed to parse CSV file: {str(e)}")
