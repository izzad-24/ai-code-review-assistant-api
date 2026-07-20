from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from app.config import settings
from app.schemas.models import AgentState, ImprovementResult


def build_improver_chain():
    llm = ChatGroq(
        api_key=settings.groq_api_key,
        model=settings.groq_model,
        temperature=settings.groq_temperature
    )
    return llm.with_structured_output(ImprovementResult)


IMPROVER_PROMPT = ChatPromptTemplate.from_messages([
    (
        "system",
        """You are an expert code improver. Your job is to rewrite code that addresses all identified issues.

You must return:
- improved_code: The COMPLETE rewritten code (not snippets — the full working version)
- changes_made: A list of strings where each string describes one specific change and why it was made

If no issues exist, make minor improvements and explain what was preserved and why."""
    ),
    (
        "human",
        """Improve this {language} code:

```{language}
{code}
```

Issues to address:
{issues_list}

Return the complete improved code and every change you made."""
    )
])


def improver_node(state: AgentState) -> dict:
    """
    Improver agent.
    Job: rewrite the code addressing all detected issues.
    Reads: state.code, state.language, state.issues
    Writes: state.improvement
    """
    if state.issues.total_issues == 0:
        issues_list = "No issues found. Focus on minor style or readability improvements if any."
    else:
        issues_list = "\n".join([
            f"- [{issue.severity}] {issue.category}: {issue.description}"
            for issue in state.issues.issues
        ])

    chain = IMPROVER_PROMPT | build_improver_chain()

    result: ImprovementResult = chain.invoke({
        "language":   state.language,
        "code":       state.code,
        "issues_list": issues_list
    })

    return {
        "improvement":  result,
        "current_step": "improvement_complete"
    }