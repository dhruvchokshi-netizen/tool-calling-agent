from langchain_core.messages import SystemMessage
from model import llm
from tools import calculator, text_stats, flaky_lookup
from langchain_core.messages import ToolMessage
import json
import time

# Make the tools available to Gemini
tools = [calculator, text_stats, flaky_lookup]

llm_with_tools = llm.bind_tools(tools)

SYSTEM_PROMPT = """
You are a helpful tool-calling AI agent.

You have access to the following tools:
- calculator: Use for mathematical calculations.
- text_stats: Use to analyse text and calculate statistics.
- flaky_lookup: Use to look up information about Python, LangGraph, and Gemini.

Use the available tools whenever necessary.
After receiving tool results, decide whether you need another tool
or whether you can provide the final answer.
"""

def llm_node(state):
    messages = state["messages"]
    delays = [1, 2, 4]

    for attempt in range(4):
        try:
            response = llm_with_tools.invoke(
                [SystemMessage(content=SYSTEM_PROMPT)] + messages
            )

            return {
                "messages": [response],
                "step_count": state["step_count"] + 1,
                "llm_attempts": state["llm_attempts"] + attempt + 1
            }

        except Exception as e:

        # Never retry a timeout
            if isinstance(e, TimeoutError):
                raise e

            if attempt == 3:
                e.llm_attempts = state["llm_attempts"] + attempt + 1
                raise e

            time.sleep(delays[attempt])


# Map tool names to their actual Python functions
tool_map = {
    "calculator": calculator,
    "text_stats": text_stats,
    "flaky_lookup": flaky_lookup
}


def tools_node(state):
    """
    Executes requested tools and records their results.
    """

    last_message = state["messages"][-1]

    tool_messages = []
    executed_tools = []

    for tool_call in last_message.tool_calls:

        tool_name = tool_call["name"]
        tool_args = tool_call["args"]
        tool_id = tool_call["id"]

        try:
            selected_tool = tool_map[tool_name]
            result = selected_tool.invoke(tool_args)

            if isinstance(result, dict) and "error" in result:
                raise RuntimeError(result["error"])

            record = {
                "tool": tool_name,
                "args": tool_args,
                "ok": True,
                "result": result
            }

        except Exception as e:

            record = {
                "tool": tool_name,
                "args": tool_args,
                "ok": False,
                "result": str(e)
            }

            result = {"error": str(e)}

        tool_messages.append(
            ToolMessage(
                content=json.dumps(result, default=str),
                tool_call_id=tool_id,
                name=tool_name
            )
        )

        executed_tools.append(record)

    return {
        "messages": tool_messages,
        "tool_calls": state["tool_calls"] + executed_tools
    }