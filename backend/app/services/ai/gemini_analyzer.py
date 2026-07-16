import logging
import json
import base64
import google.generativeai as genai
from app.config import settings
from app.models.diff import DiffResult

logger = logging.getLogger(__name__)


class AnalysisResponse:
    """Response from AI analysis."""

    def __init__(
        self,
        summary: str,
        severity: str = "medium",
        root_causes: list = None,
        recommendations: list = None,
    ):
        self.summary = summary
        self.severity = severity  # critical, high, medium, low
        self.root_causes = root_causes or []
        self.recommendations = recommendations or []

    def to_dict(self):
        return {
            "summary": self.summary,
            "severity": self.severity,
            "root_causes": self.root_causes,
            "recommendations": self.recommendations,
        }


class GeminiAnalyzer:
    """Analyze spreadsheet diffs using Google Gemini API."""

    def __init__(self):
        """Initialize Gemini analyzer with API key."""
        api_key = settings.google_gemini2_flash_model_api_key
        logger.info(f"API key from settings: {api_key[:30] if api_key else 'EMPTY'}...")

        if not api_key:
            logger.warning("Gemini API key not configured")
            self.enabled = False
            return

        try:
            # Decode API key if it's base64-encoded
            try:
                decoded = base64.b64decode(api_key).decode('utf-8')
                logger.info(f"Decoded API key: {decoded[:30]}...")
                # If it looks like a real API key, use it
                if decoded.startswith('AIza'):
                    api_key = decoded
                    logger.info("Using decoded API key")
            except Exception as e:
                # If decoding fails, use as-is
                logger.info(f"Decode failed, using raw key: {e}")
                pass

            genai.configure(api_key=api_key)
            # Use gemini-2.5-flash (more reliable and feature-rich)
            self.model = genai.GenerativeModel("gemini-2.5-flash")
            self.enabled = True
            logger.info("Gemini API initialized successfully (gemini-2.5-flash)")
        except Exception as e:
            logger.error(f"Failed to initialize Gemini API: {e}")
            self.enabled = False

    def analyze_changes(self, diff_result: DiffResult) -> AnalysisResponse:
        """Analyze diff results and return AI-powered insights."""
        if not self.enabled:
            return self._fallback_analysis(diff_result)

        try:
            # Extract summary of changes
            summary_text = self._extract_change_summary(diff_result)

            # Build prompt
            prompt = self._build_prompt(diff_result, summary_text)

            # Call Gemini API
            logger.info("Calling Gemini API for analysis...")
            response = self.model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.3,
                    max_output_tokens=500,
                    top_p=0.8,
                ),
            )

            # Parse response
            analysis = self._parse_response(response.text, diff_result)
            logger.info(f"Analysis complete: severity={analysis.severity}")
            return analysis

        except Exception as e:
            logger.error(f"Error calling Gemini API: {e}")
            return self._fallback_analysis(diff_result)

    def _extract_change_summary(self, diff_result: DiffResult) -> str:
        """Convert DiffResult to human-readable summary."""
        stats = diff_result.stats

        summary = f"""
Spreadsheet Comparison Summary:
- Total rows: {stats.total_rows}
- Rows matched: {stats.matched_rows}
- Rows added: {stats.inserted_rows}
- Rows deleted: {stats.deleted_rows}
- Cell changes in matched rows: {stats.total_changes}
- Overall change percentage: {stats.percent_changed:.1f}%

Detected changes suggest:
"""

        if stats.percent_changed > 50:
            summary += "- Significant changes (>50% modified)"
        elif stats.percent_changed > 20:
            summary += "- Moderate changes (20-50% modified)"
        elif stats.percent_changed > 0:
            summary += "- Minor changes (<20% modified)"
        else:
            summary += "- No cell-level changes detected"

        return summary

    def _build_prompt(self, diff_result: DiffResult, summary: str) -> str:
        """Build the analysis prompt for Gemini."""
        return f"""You are an expert QA analyst specializing in test automation.

{summary}

Files compared:
- Original: {diff_result.sheet1_name}
- Modified: {diff_result.sheet2_name}

Please provide a brief analysis (under 200 words) covering:

1. **What Changed**: Describe the nature of changes (new tests, removed tests, modified scores, etc.)

2. **Assessment**: Is this a REGRESSION (tests failing/scores dropping), IMPROVEMENT (tests passing/scores rising), or NEUTRAL change?

3. **Root Cause**: What might have caused these changes? (code change, environment difference, new tests added, etc.)

4. **QA Action**: What should QA do next?

Format your response as JSON with these exact keys:
{{
  "summary": "1-2 sentence overview",
  "severity": "critical/high/medium/low",
  "root_causes": ["cause1", "cause2"],
  "recommendations": ["action1", "action2"]
}}

Base severity on:
- CRITICAL: Tests going from PASS to FAIL, or large score drops (>20 points)
- HIGH: New test failures or significant changes (10-20 point drops)
- MEDIUM: Moderate changes (5-10 point drops) or new tests added
- LOW: Minor changes (<5 points) or improvements"""

    def _parse_response(
        self, response_text: str, diff_result: DiffResult
    ) -> AnalysisResponse:
        """Parse Gemini response into structured format."""
        try:
            # Try to extract JSON from response
            json_str = response_text
            if "{" in response_text:
                json_str = response_text[response_text.find("{") :]
            if "}" in json_str:
                json_str = json_str[: json_str.rfind("}") + 1]

            data = json.loads(json_str)

            return AnalysisResponse(
                summary=data.get(
                    "summary", "Analysis of spreadsheet differences completed."
                ),
                severity=data.get("severity", "medium"),
                root_causes=data.get("root_causes", []),
                recommendations=data.get("recommendations", []),
            )

        except json.JSONDecodeError:
            logger.warning("Failed to parse Gemini JSON response, using fallback")
            return self._fallback_analysis(diff_result)

    def _fallback_analysis(self, diff_result: DiffResult) -> AnalysisResponse:
        """Provide fallback analysis when API is unavailable."""
        stats = diff_result.stats
        percent_changed = stats.percent_changed

        # Determine severity based on change percentage
        if percent_changed > 50:
            severity = "high"
            summary = "Significant changes detected (>50% of rows modified). Recommend thorough testing."
        elif percent_changed > 20:
            severity = "medium"
            summary = f"Moderate changes detected ({percent_changed:.1f}% modified). Review test results carefully."
        elif percent_changed > 0:
            severity = "low"
            summary = f"Minor changes detected ({percent_changed:.1f}% modified). Changes appear to be isolated."
        else:
            severity = "low"
            summary = "No changes detected in matched rows. Sheets appear equivalent."

        # Determine root causes based on row changes
        root_causes = []
        if stats.inserted_rows > stats.deleted_rows:
            root_causes.append("New test cases or data added")
        if stats.deleted_rows > stats.inserted_rows:
            root_causes.append("Test cases or data removed")
        if stats.total_changes > 0:
            root_causes.append("Test results or scores modified")
        if not root_causes:
            root_causes.append("Data organization or row ordering changed")

        # Generate recommendations
        recommendations = [
            "Review the modified test cases in detail",
            "Check if changes align with recent code updates",
            "Re-run affected tests to confirm results",
        ]

        return AnalysisResponse(
            summary=summary,
            severity=severity,
            root_causes=root_causes,
            recommendations=recommendations,
        )
