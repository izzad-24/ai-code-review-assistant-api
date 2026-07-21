from langgraph.graph import StateGraph, END
from app.schemas.models import AgentState
from app.agents.analyzer import analyzer_node
from app.agents.issue_detector import issue_detector_node
from app.agents.improver import improver_node


# Adapter + error wrapper for AI agents 
def make_safe_node(fn):
    """
    Wraps an agent function with two guarantees:
    1. State is always an AgentState object (not a raw dict)
    2. Any exception is caught and stored in state.error
    """
    def wrapped(state) -> dict:
        if isinstance(state, dict):
            state = AgentState(**state)
        try:
            return fn(state)
        except Exception as e:
            return {
                "error": f"{fn.__name__} failed: {str(e)}",
                "current_step": "error"
            }
    return wrapped


# Conditional edge router, the next "-->" in workflow
# After each agent, check if an error was recorded.
def check_error(state) -> str:
    """
    After each agent, check if an error was recorded.
    Return 'end' to stop the pipeline, 'continue' to proceed.
    """
    error = state.get("error") if isinstance(state, dict) else state.error
    return "end" if error else "continue"


# The main Pipeline builder 
def build_pipeline():
    workflow = StateGraph(AgentState)

    # Register each agent as a named node
    workflow.add_node("analyzer",       make_safe_node(analyzer_node))
    workflow.add_node("issue_detector", make_safe_node(issue_detector_node))
    workflow.add_node("improver",       make_safe_node(improver_node))

    # Set where the pipeline starts
    workflow.set_entry_point("analyzer")

    # After analyzer: check for errors, then route
    workflow.add_conditional_edges(
        "analyzer",     # run this node
        check_error,    # call function to decide next step
        {"continue": "issue_detector", "end": END} # if continue, go to issue_detector
    )                                              # if end, go to END

    # After issue_detector: check for errors, then route
    workflow.add_conditional_edges(
        "issue_detector",
        check_error,
        {"continue": "improver", "end": END}
    )

    # After improver: always end
    workflow.add_edge("improver", END)

    # Compile the graph
    return workflow.compile()


# Compile once when this module is imported
pipeline = build_pipeline()