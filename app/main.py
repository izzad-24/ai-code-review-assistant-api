from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.schemas.models import (
    CodeReviewRequest,
    ReviewResponse,
    AgentState
)
from app.graph.pipeline import pipeline


# ── App initialisation ─────────────────────────────────────────────────────────
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description=(
        "A multi-agent AI pipeline that reviews code for quality, "
        "detects issues, and returns an improved version. "
        "Built with LangGraph, Groq LLaMA 3.3 70B, and FastAPI."
    ),
    docs_url="/docs",
    redoc_url="/redoc"
)


# ── CORS middleware ────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Helper ─────────────────────────────────────────────────────────────────────
def get_from_result(obj, key, default=None):
    """Safely read a key from either a dict or Pydantic object."""
    if isinstance(obj, dict):
        return obj.get(key, default)
    return getattr(obj, key, default)


# ── Routes ─────────────────────────────────────────────────────────────────────
@app.get("/health", tags=["System"])
def health_check():
    """
    Verify the service is running.
    Use this to confirm deployment is live before sending review requests.
    """
    return {
        "status": "ok",
        "app":    settings.app_name,
        "version": settings.app_version,
        "model":  settings.groq_model
    }


@app.post("/review", response_model=ReviewResponse, tags=["Review"])
def review_code(request: CodeReviewRequest):
    """
    Submit a code snippet for AI-powered review.

    The pipeline runs three agents in sequence:
    1. **Analyzer**       — explains the code and scores quality
    2. **Issue Detector** — finds bugs, security flaws, and bad practices
    3. **Improver**       — rewrites the code addressing all issues

    Returns a structured review with analysis, issues, and improved code.
    """
    # Build the initial shared state for the pipeline
    initial_state = AgentState(
        code=request.code,
        language=request.language.value,
        context=request.context
    )

    # Run the full pipeline
    result = pipeline.invoke(initial_state)

    # Check if any agent recorded an error
    error = get_from_result(result, "error")
    if error:
        raise HTTPException(
            status_code=500,
            detail=f"Pipeline error: {error}"
        )

    # Assemble the final response from agent outputs
    analysis    = get_from_result(result, "analysis")
    issues      = get_from_result(result, "issues")
    improvement = get_from_result(result, "improvement")

    # Validate all agents completed successfully
    if not all([analysis, issues, improvement]):
        raise HTTPException(
            status_code=500,
            detail="Pipeline completed but one or more agents returned no output."
        )

    return ReviewResponse(
        language=request.language.value,
        analysis=analysis,
        issues=issues,
        improvement=improvement
    )