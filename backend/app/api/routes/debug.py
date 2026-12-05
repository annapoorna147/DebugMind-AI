from fastapi import APIRouter
from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.services.debugger.bug_detector import detect_bugs
from app.services.debugger.report_generator import generate_report
from app.services.debugger.fix_recommender import recommend_fixes
from app.services.debugger.safe_fixer import apply_safe_fixes
from app.services.ai.ai_debugger import analyze_with_ai
from app.services.analyzer.code_quality_analyzer import analyze_code_quality

router = APIRouter()


class DebugRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    code: str = Field(..., min_length=1, max_length=50_000)
    traceback: str | None = Field(default=None, max_length=20_000)

    @field_validator("code")
    @classmethod
    def validate_code(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Code cannot contain only whitespace.")
        return value

    @field_validator("traceback")
    @classmethod
    def validate_traceback(cls, value: str | None) -> str | None:
        if value is not None and not value.strip():
            raise ValueError("Traceback cannot contain only whitespace.")
        return value


class FixRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    code: str = Field(..., min_length=1, max_length=50_000)

    @field_validator("code")
    @classmethod
    def validate_code(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Code cannot contain only whitespace.")
        return value


@router.post("/debug")
async def debug_code(request: DebugRequest):
    analysis = detect_bugs(
        request.code,
        request.traceback
    )

    report = generate_report(analysis)

    fix_recommendations = recommend_fixes(
        report.get("findings", [])
    )

    report["fix_recommendations"] = fix_recommendations

    code_quality = analyze_code_quality(request.code)
    report["code_quality"] = code_quality

    ai_result = analyze_with_ai(request.code, report)
    report["ai_analysis"] = ai_result

    return report


@router.post("/fix")
async def fix_code(request: FixRequest):
    result = apply_safe_fixes(request.code)

    return {
        "original_code": request.code,
        "fix_result": result
    }
