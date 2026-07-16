import logging
import tempfile
import shutil
import uuid
from pathlib import Path
from fastapi import APIRouter, UploadFile, File, HTTPException
from pydantic import BaseModel
from app.config import settings
from app.services.parser.parser_manager import ParserManager
from app.services.diff.engine import DiffEngine
from app.models.diff import DiffResult

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["upload"])

# File upload sessions stored in memory (for MVP)
upload_sessions = {}


class UploadResponse(BaseModel):
    """Response after uploading files."""
    session_id: str
    file1_name: str
    file2_name: str
    message: str


class CompareRequest(BaseModel):
    """Request to compare files."""
    session_id: str


@router.post("/upload", response_model=UploadResponse)
async def upload_files(file1: UploadFile = File(...), file2: UploadFile = File(...)):
    """
    Upload two spreadsheet files for comparison.
    Supported formats: .xlsx, .csv, .ods
    """
    session_id = str(uuid.uuid4())
    session_dir = Path(settings.temp_upload_dir) / session_id
    session_dir.mkdir(parents=True, exist_ok=True)

    try:
        # Validate file types
        parser_manager = ParserManager()
        supported = parser_manager.get_supported_formats()

        for file in [file1, file2]:
            file_ext = Path(file.filename).suffix.lower()
            if file_ext not in supported:
                raise HTTPException(
                    status_code=422,
                    detail=f"Unsupported file format: {file_ext}. "
                    f"Supported: {', '.join(supported)}",
                )

        # Validate file sizes (max 10MB each)
        max_size = settings.max_file_size_mb * 1024 * 1024

        for file in [file1, file2]:
            contents = await file.read()
            if len(contents) > max_size:
                raise HTTPException(
                    status_code=413,
                    detail=f"File too large: {file.filename}. "
                    f"Max size: {settings.max_file_size_mb}MB",
                )

            # Save file
            file_path = session_dir / file.filename
            with open(file_path, "wb") as f:
                f.write(contents)
            await file.seek(0)  # Reset for potential re-read

        # Store session info
        upload_sessions[session_id] = {
            "file1_path": str(session_dir / file1.filename),
            "file1_name": file1.filename,
            "file2_path": str(session_dir / file2.filename),
            "file2_name": file2.filename,
            "session_dir": str(session_dir),
        }

        logger.info(
            f"Upload successful: session {session_id}, "
            f"files: {file1.filename}, {file2.filename}"
        )

        return UploadResponse(
            session_id=session_id,
            file1_name=file1.filename,
            file2_name=file2.filename,
            message=f"Files uploaded successfully. Ready to compare.",
        )

    except HTTPException:
        # Clean up on HTTP errors
        if session_dir.exists():
            shutil.rmtree(session_dir)
        raise
    except Exception as e:
        # Clean up on other errors
        if session_dir.exists():
            shutil.rmtree(session_dir)
        logger.error(f"Upload error: {e}")
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")


@router.post("/compare")
async def compare_files(request: CompareRequest) -> DiffResult:
    """
    Compare two previously uploaded spreadsheet files.
    Returns detailed diff with row-by-row and cell-level changes.
    """
    session_id = request.session_id

    # Validate session
    if session_id not in upload_sessions:
        raise HTTPException(
            status_code=404,
            detail=f"Session not found: {session_id}",
        )

    session = upload_sessions[session_id]
    session_dir = Path(session["session_dir"])

    try:
        # Parse files
        parser_manager = ParserManager()
        sheet1 = parser_manager.parse(session["file1_path"])
        sheet2 = parser_manager.parse(session["file2_path"])

        logger.info(f"Parsed both files for session {session_id}")

        # Run diff
        diff_engine = DiffEngine()
        result = diff_engine.compare(sheet1, sheet2)

        logger.info(
            f"Comparison complete for session {session_id}: "
            f"{result.stats.total_changes} changes"
        )

        return result

    except Exception as e:
        logger.error(f"Comparison error for session {session_id}: {e}")
        raise HTTPException(status_code=500, detail=f"Comparison failed: {str(e)}")

    finally:
        # Clean up session files
        if session_dir.exists():
            shutil.rmtree(session_dir)
            del upload_sessions[session_id]
            logger.info(f"Cleaned up session {session_id}")


@router.get("/upload/formats")
async def get_supported_formats():
    """Get list of supported file formats."""
    parser_manager = ParserManager()
    return {
        "supported_formats": parser_manager.get_supported_formats(),
        "max_file_size_mb": settings.max_file_size_mb,
    }
