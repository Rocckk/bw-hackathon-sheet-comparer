from abc import ABC, abstractmethod
from pathlib import Path
from app.models.sheet import Sheet


class BaseParser(ABC):
    """Abstract base class for spreadsheet parsers."""

    @abstractmethod
    def parse(self, file_path: str) -> Sheet:
        """Parse a file and return a Sheet object."""
        pass

    @abstractmethod
    def supports(self, file_path: str) -> bool:
        """Check if this parser can handle the file."""
        pass
