# the API contract (to receive & send data of every parts of the system)
from pydantic import BaseModel, Field # validation and serialization
from typing import Optional
from enum import Enum


# Allowed list of programming languages to pass
class SupportedLanguage(str, Enum):
    python     = "python"
    javascript = "javascript"
    typescript = "typescript"
    java       = "java"
    cpp        = "cpp"
    go         = "go"
    rust       = "rust"
    sql        = "sql"
    other      = "other"


# Specify what the client sends to the API
class CodeReviewRequest(BaseModel):
    code: str = Field(
        ...,
        min_length=10, # code must be more than 10 characters
        description="The code snippet to review"
    )
    language: SupportedLanguage = Field(
        default=SupportedLanguage.python, # getting from SupportedLanguage
        description="Programming language of the snippet"
    )
    context: Optional[str] = Field(
        default=None,
        description="Optional: what is this code supposed to do?"
    )


# Agents functionalities
# Agent 1: Code Analysis
class AnalysisResult(BaseModel):
    summary: str = Field(description="What the code does, in plain English")
    quality_score: int = Field(
        description="Code quality score from 1 to 10",
        ge=1,
        le=10
    )
    complexity: str = Field(description="Low / Medium / High")

# Agent 2: Issue Identification
class IssueItem(BaseModel):
    severity: str = Field(description="Low / Medium / High / Critical")
    category: str = Field(description="e.g. Bug, Security, Performance, Style")
    description: str = Field(description="What the issue is")
    line_hint: Optional[str] = Field(
        default=None,
        description="Approximate location in the code if identifiable"
    )

# Agent 3: Issue Reporting
class IssuesResult(BaseModel):
    issues: list[IssueItem]
    total_issues: int

# Agent 4: Code Improvement
class ImprovementResult(BaseModel):
    improved_code: str = Field(description="The rewritten, improved code")
    changes_made: list[str] = Field(description="Bullet list of what was changed and why")

# AgentState act as a shared notebook
# The shared notebook passed between agents (LangGraph state)
# Each agent reads from it & writes their result back into it 
class AgentState(BaseModel):
    # Input (set once at the start, never changed)
    code: str
    language: str
    context: Optional[str] = None

    # Each agent fills in their section
    analysis: Optional[AnalysisResult]   = None
    issues:   Optional[IssuesResult]     = None
    improvement: Optional[ImprovementResult] = None

    # Tracks which agent ran last (useful for debugging)
    current_step: str = "start"
    error: Optional[str] = None

# Final output of all agents combined into a single response
# API sends BACK to the client 
class ReviewResponse(BaseModel):
    language: str
    analysis: AnalysisResult
    issues: IssuesResult
    improvement: ImprovementResult
    status: str = "success"