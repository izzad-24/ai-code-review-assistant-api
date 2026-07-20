from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from app.config import settings
from app.schemas.models import AgentState, IssuesResult


def build_issue_detector_chain():
    llm = ChatGroq(
        api_key=settings.groq_api_key,
        model=settings.groq_model,
        temperature=settings.groq_temperature
    )
    return llm.with_structured_output(IssuesResult)


ISSUE_DETECTOR_PROMPT = ChatPromptTemplate.from_messages([
    (
        "system",
        """You are a senior code reviewer specialising in finding problems.

For each issue found, provide:
- severity: Exactly one of "Low", "Medium", "High", or "Critical"
- category: Exactly one of "Bug", "Security", "Performance", "Style", "Logic", "Best Practice"
- description: A clear explanation of the issue
- line_hint: Approximate location if identifiable (e.g. "Line 5", "function foo()"), or null

Also return total_issues as the count of issues found.
If the code is clean, return an empty issues list with total_issues: 0.
Be thorough but precise — do not invent issues that are not there."""
    ),
    (
        "human",
        """Find all issues in this {language} code:

```{language}
{code}
```

For context, the analyzer noted: {summary} (quality score: {quality_score}/10).

List every issue you find."""
    )
])


def issue_detector_node(state: AgentState) -> dict:
    """
    Issue detector agent.
    Job: find bugs, security issues, bad practices, performance problems.
    Reads: state.code, state.language, state.analysis
    Writes: state.issues
    """
    chain = ISSUE_DETECTOR_PROMPT | build_issue_detector_chain()

    result: IssuesResult = chain.invoke({
        "language":     state.language,
        "code":         state.code,
        "summary":      state.analysis.summary,
        "quality_score": state.analysis.quality_score
    })

    # Guarantee the count is always accurate regardless of what LLM returns
    result.total_issues = len(result.issues)

    return {
        "issues":       result,
        "current_step": "issues_detected"
    }