import logging
from app.models.sheet import Sheet, Row
from app.services.parser.base_parser import BaseParser

logger = logging.getLogger(__name__)


class ODSParser(BaseParser):
    """Parser for ODS (OpenDocument Spreadsheet) files."""

    def supports(self, file_path: str) -> bool:
        """Check if file is .ods format."""
        return file_path.lower().endswith('.ods')

    def parse(self, file_path: str) -> Sheet:
        """Parse ODS file and return Sheet object."""
        try:
            # Import here to avoid issues if ezodf is not installed
            import ezodf

            doc = ezodf.opendoc(file_path)
            sheets = doc.sheets

            if not sheets:
                raise ValueError("No sheets found in ODS file")

            sheet_obj = sheets[0]
            rows = []
            max_col = 0

            for row_idx, row in enumerate(sheet_obj.rows(), 1):
                cells = []
                for cell in row:
                    # Get cell value, handle different types
                    cell_value = ""
                    if cell.value is not None:
                        cell_value = str(cell.value).strip()
                    cells.append(cell_value)

                if cells:
                    max_col = max(max_col, len(cells))
                    rows.append(Row(row_number=row_idx, cells=cells))

            sheet = Sheet(
                name=sheet_obj.name or "Sheet1",
                rows=rows,
                columns=max_col,
                total_rows=len(rows),
            )

            logger.info(f"Parsed ODS file: {len(rows)} rows, {max_col} columns")
            return sheet

        except ImportError:
            logger.error("ezodf module not installed")
            raise ValueError("ODS support requires ezodf library")
        except Exception as e:
            logger.error(f"Error parsing ODS file: {e}")
            raise ValueError(f"Failed to parse ODS file: {str(e)}")
