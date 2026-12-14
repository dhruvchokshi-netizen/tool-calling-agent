from graph import route_after_llm
from langchain_core.messages import AIMessage

state = {
    "messages": [
        AIMessage(
            content="",
            tool_calls=[
                {
                    "name": "calculator",
                    "args": {"expression": "1 + 1"},
                    "id": "test_call",
                    "type": "tool_call"
                }
            ]
        )
    ],
    "step_count": 6,
    "tool_calls": [],
    "llm_attempts": 6
}

print("Routing decision:", route_after_llm(state))