import sys
import json
import time

from langchain_core.messages import HumanMessage, AIMessage
from graph import run_agent


def main():

    start_time = time.time()

    if len(sys.argv) < 2:
        print(json.dumps({"error": "Please provide a prompt."}))
        sys.exit(1)

    task = " ".join(sys.argv[1:])

    initial_state = {
        "messages": [HumanMessage(content=task)],
        "step_count": 0,
        "tool_calls": [],
        "llm_attempts": 0
    }

    try:
        result = run_agent(initial_state)

        answer = ""

        for message in reversed(result["messages"]):
            if isinstance(message, AIMessage) and not message.tool_calls:
                content = message.content

                if isinstance(content, str):
                    answer = content
                elif isinstance(content, list):
                    answer = " ".join(
                        block["text"]
                        for block in content
                        if isinstance(block, dict) and "text" in block
                    )
                break

        status = "SUCCESS"

        if "Maximum step limit reached" in answer:
            status = "MAX_STEPS"

        output = {
            "task": task,
            "status": status,
            "answer": answer,
            "steps": result["tool_calls"],
            "llm_attempts": result["llm_attempts"],
            "duration_sec": round(time.time() - start_time, 2)
        }

        print(json.dumps(output, default=str))
        sys.exit(0 if status == "SUCCESS" else 1)

    except Exception as e:
        output = {
            "task": task,
            "status": "TIMEOUT" if isinstance(e, TimeoutError) else "FAILED",
            "answer": str(e),
            "steps": [],
            "llm_attempts": getattr(
                e, "llm_attempts", initial_state["llm_attempts"]
            ),
            "duration_sec": round(time.time() - start_time, 2)
        }

        print(json.dumps(output))
        sys.exit(1)


if __name__ == "__main__":
    main()