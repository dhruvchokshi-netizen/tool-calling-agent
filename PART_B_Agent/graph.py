
from langgraph.graph import StateGraph, START, END
from langchain_core.messages import AIMessage
from state import AgentState
from nodes import llm_node, tools_node
import signal

MAX_STEPS = 6


# Decide where to go after the LLM node
def route_after_llm(state):

    last_message = state["messages"][-1]

    # Stop if the LLM has reached the step limit
    if state["step_count"] >= MAX_STEPS:
        if last_message.tool_calls:
            return "limit"

    # Execute tools if requested
    if last_message.tool_calls:
        return "tools"

    # Otherwise, finish
    return END


# Handle maximum-step termination
def limit_node(state):
    return {
        "messages": [
            AIMessage(
                content="Maximum step limit reached. Stopping execution."
            )
        ]
    }


# Create graph
workflow = StateGraph(AgentState)

# Register nodes
workflow.add_node("llm", llm_node)
workflow.add_node("tools", tools_node)
workflow.add_node("limit", limit_node)

# Define graph flow
workflow.add_edge(START, "llm")

workflow.add_conditional_edges(
    "llm",
    route_after_llm,
    {
        "tools": "tools",
        "limit": "limit",
        END: END
    }
)

workflow.add_edge("tools", "llm")
workflow.add_edge("limit", END)

# Compile
graph = workflow.compile()


TIMEOUT_SECONDS = 60


def timeout_handler(signum, frame):
    raise TimeoutError("Agent exceeded the 60-second time limit.")


def run_agent(initial_state):
    """
    Runs the agent with an overall execution timeout.
    """

    previous_handler = signal.getsignal(signal.SIGALRM)

    signal.signal(signal.SIGALRM, timeout_handler)
    signal.setitimer(signal.ITIMER_REAL, TIMEOUT_SECONDS)

    try:
        result = graph.invoke(initial_state)
        return result

    finally:
        # Cancel the timer after execution
        signal.setitimer(signal.ITIMER_REAL, 0)

        # Restore the previous signal handler
        signal.signal(signal.SIGALRM, previous_handler)
