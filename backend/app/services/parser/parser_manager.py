import logging
from app.models.sheet import Sheet
from app.services.parser.excel_parser import ExcelParser
from app.services.parser.csv_parser import CSVParser
from app.services.parser.ods_parser import ODSParser

logger = logging.getLogger(__name__)


class ParserManager:
    """Manages file parsing by selecting the appropriate parser."""

    def __init__(self):
        self.parsers = [
            ExcelParser(),
            CSVParser(),
            ODSParser(),
        ]

    def parse(self, file_path: str) -> Sheet:
        """Parse a file using the appropriate parser."""
        # Find matching parser
        for parser in self.parsers:
            if parser.supports(file_path):
                return parser.parse(file_path)

        # No parser found
        raise ValueError(
            f"Unsupported file format. Supported formats: .xlsx, .csv, .ods"
        )

    def get_supported_formats(self) -> list[str]:
        """Return list of supported file formats."""
        return [".xlsx", ".csv", ".ods"]
