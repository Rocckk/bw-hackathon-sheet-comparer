import logging
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.models.diff import DiffResult
from app.services.ai.gemini_analyzer import GeminiAnalyzer

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/ai", tags=["ai"])


class AnalysisRequest(BaseModel):
    """Request to analyze a diff result."""

    diff_result: DiffResult


class AnalysisResponse(BaseModel):
    """Response containing AI analysis."""

    summary: str
    severity: str
    root_causes: list[str]
    recommendations: list[str]


@router.post("/analyze", response_model=AnalysisResponse)
async def analyze_diff(request: AnalysisRequest) -> AnalysisResponse:
    """
    Analyze spreadsheet diff using Gemini AI.
    Returns insights about what changed and why.
    """
    try:
        analyzer = GeminiAnalyzer()
        analysis = analyzer.analyze_changes(request.diff_result)

        logger.info(
            f"Analysis complete: {analysis.severity} severity, "
            f"{len(analysis.recommendations)} recommendations"
        )

        return AnalysisResponse(
            summary=analysis.summary,
            severity=analysis.severity,
            root_causes=analysis.root_causes,
            recommendations=analysis.recommendations,
        )

    except Exception as e:
        logger.error(f"Analysis error: {e}")
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")
