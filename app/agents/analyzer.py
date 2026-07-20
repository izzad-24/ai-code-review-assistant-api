from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from app.config import settings
from app.schemas.models import AgentState, AnalysisResult


def build_analyzer_chain():
    llm = ChatGroq(
        api_key=settings.groq_api_key,
        model=settings.groq_model,
        temperature=settings.groq_temperature
    )
    return llm.with_structured_output(AnalysisResult)


ANALYZER_PROMPT = ChatPromptTemplate.from_messages([
    (
        "system",
        """You are an expert code analyst. Read the code carefully and produce a structured analysis.

You must return:
- summary: A plain English explanation of what the code does
- quality_score: An integer from 1 to 10 rating overall code quality
- complexity: Exactly one of "Low", "Medium", or "High"

Be objective and precise."""
    ),
    (
        "human",
        """Analyze this {language} code:

```{language}
{code}
```

{context_section}

Provide your structured analysis."""
    )
])


def analyzer_node(state: AgentState) -> dict:
    """
    Analyzer agent.
    Job: understand what the code does and score its quality.
    Reads: state.code, state.language, state.context
    Writes: state.analysis
    """
    context_section = (
        f"Additional context: {state.context}"
        if state.context
        else "No additional context provided."
    )

    chain = ANALYZER_PROMPT | build_analyzer_chain()

    result: AnalysisResult = chain.invoke({
        "language": state.language,
        "code":     state.code,
        "context_section": context_section
    })

    return {
        "analysis":     result,
        "current_step": "analysis_complete"
    }