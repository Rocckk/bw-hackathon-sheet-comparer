import logging
from typing import Dict, List, Optional
from difflib import SequenceMatcher
from datetime import datetime
from app.models.sheet import Sheet, Row
from app.models.diff import (
    DiffResult,
    RowDiff,
    CellChange,
    ChangeType,
    DiffStats,
)

logger = logging.getLogger(__name__)


class DiffEngine:
    """Core diff algorithm for comparing spreadsheets."""

    def __init__(self, similarity_threshold: float = 0.7):
        """Initialize diff engine with similarity threshold."""
        self.similarity_threshold = similarity_threshold

    def compare(self, sheet1: Sheet, sheet2: Sheet) -> DiffResult:
        """Compare two sheets and return diff result."""
        logger.info(
            f"Comparing sheets: {sheet1.name} ({sheet1.total_rows} rows) "
            f"vs {sheet2.name} ({sheet2.total_rows} rows)"
        )

        # Step 1: Match rows
        row_matches = self._match_rows(sheet1.rows, sheet2.rows)

        # Step 2: Diff matched rows and create row diffs
        row_diffs = self._create_row_diffs(
            sheet1.rows, sheet2.rows, row_matches
        )

        # Step 3: Calculate statistics
        stats = self._calculate_stats(sheet1, sheet2, row_diffs)

        # Step 4: Create result
        result = DiffResult(
            sheet1_name=sheet1.name,
            sheet2_name=sheet2.name,
            rows=row_diffs,
            stats=stats,
            comparison_timestamp=datetime.utcnow().isoformat() + "Z",
        )

        logger.info(
            f"Diff complete: {stats.total_changes} changes, "
            f"{stats.percent_changed:.1f}% changed"
        )
        return result

    def _match_rows(self, rows1: List[Row], rows2: List[Row]) -> Dict[int, Optional[int]]:
        """
        Match rows from sheet1 to sheet2.
        Returns dict: {sheet1_row_idx: sheet2_row_idx or None}
        """
        matches = {}
        used_indices = set()

        # Fast path: if same number of rows, match by position
        if len(rows1) == len(rows2):
            for i in range(len(rows1)):
                matches[i] = i
            logger.info(f"Matched {len(rows1)} rows by position (equal row count)")
            return matches

        # Fuzzy matching for different row counts
        for i, row1 in enumerate(rows1):
            best_match = None
            best_score = self.similarity_threshold

            for j, row2 in enumerate(rows2):
                if j in used_indices:
                    continue

                similarity = self._calculate_row_similarity(row1, row2)
                if similarity > best_score:
                    best_score = similarity
                    best_match = j

            if best_match is not None:
                matches[i] = best_match
                used_indices.add(best_match)
            else:
                matches[i] = None  # Row deleted

        logger.info(
            f"Matched {len(used_indices)} of {len(rows1)} rows "
            f"({len(rows1) - len(used_indices)} deleted)"
        )
        return matches

    def _calculate_row_similarity(self, row1: Row, row2: Row) -> float:
        """Calculate similarity between two rows (0.0 to 1.0)."""
        cells1 = [str(c).lower().strip() for c in row1.cells]
        cells2 = [str(c).lower().strip() for c in row2.cells]

        matcher = SequenceMatcher(None, cells1, cells2)
        return matcher.ratio()

    def _create_row_diffs(
        self,
        rows1: List[Row],
        rows2: List[Row],
        matches: Dict[int, Optional[int]],
    ) -> List[RowDiff]:
        """Create row diffs from matches."""
        row_diffs = []
        used_sheet2_rows = set()

        # Process matched/deleted rows
        for i1, i2 in matches.items():
            row1 = rows1[i1]

            if i2 is None:
                # Row deleted
                row_diff = RowDiff(
                    row_number=row1.row_number,
                    row_status="deleted",
                    cells=[],
                    change_count=0,
                )
                row_diffs.append(row_diff)
            else:
                # Row matched - diff cells
                row2 = rows2[i2]
                used_sheet2_rows.add(i2)
                cell_diffs = self._diff_cells(row1, row2)
                change_count = sum(
                    1 for c in cell_diffs if c.change_type != ChangeType.UNCHANGED
                )

                row_diff = RowDiff(
                    row_number=row1.row_number,
                    row_status="matched",
                    cells=cell_diffs,
                    change_count=change_count,
                )
                row_diffs.append(row_diff)

        # Process inserted rows (in sheet2 but not matched)
        for j2, row2 in enumerate(rows2):
            if j2 not in used_sheet2_rows:
                row_diff = RowDiff(
                    row_number=row2.row_number,
                    row_status="inserted",
                    cells=[],
                    change_count=0,
                )
                row_diffs.append(row_diff)

        return row_diffs

    def _diff_cells(self, row1: Row, row2: Row) -> List[CellChange]:
        """Compare cells in two rows."""
        cell_diffs = []
        max_cols = max(len(row1.cells), len(row2.cells))

        for col_idx in range(max_cols):
            cell1 = row1.cells[col_idx] if col_idx < len(row1.cells) else ""
            cell2 = row2.cells[col_idx] if col_idx < len(row2.cells) else ""

            # Normalize for comparison
            val1 = str(cell1).strip().lower() if cell1 else ""
            val2 = str(cell2).strip().lower() if cell2 else ""

            if val1 == val2:
                change_type = ChangeType.UNCHANGED
            elif not val1 and val2:
                change_type = ChangeType.ADDED
            elif val1 and not val2:
                change_type = ChangeType.REMOVED
            else:
                change_type = ChangeType.MODIFIED

            cell_diff = CellChange(
                col=col_idx,
                col_name=None,
                before=cell1 if cell1 else None,
                after=cell2 if cell2 else None,
                change_type=change_type,
            )
            cell_diffs.append(cell_diff)

        return cell_diffs

    def _calculate_stats(
        self, sheet1: Sheet, sheet2: Sheet, row_diffs: List[RowDiff]
    ) -> DiffStats:
        """Calculate statistics about the diff."""
        matched_rows = sum(1 for r in row_diffs if r.row_status == "matched")
        inserted_rows = sum(1 for r in row_diffs if r.row_status == "inserted")
        deleted_rows = sum(1 for r in row_diffs if r.row_status == "deleted")
        changed_rows = sum(1 for r in row_diffs if r.change_count > 0)
        total_changes = sum(r.change_count for r in row_diffs)

        total_rows = max(sheet1.total_rows, sheet2.total_rows)
        percent_changed = (
            (changed_rows / total_rows * 100) if total_rows > 0 else 0
        )

        return DiffStats(
            total_rows=total_rows,
            matched_rows=matched_rows,
            inserted_rows=inserted_rows,
            deleted_rows=deleted_rows,
            total_changes=total_changes,
            changed_rows=changed_rows,
            percent_changed=percent_changed,
        )
