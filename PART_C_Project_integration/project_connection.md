# Part C: Connect It to the Project

### 1. Which component will run your agent.py, and what will it pass in and read out?

The **Agent Container**, managed by the Container Manager (Docker), will execute my `agent.py` file. The Scheduler/Worker picks up a task from RabbitMQ and instructs the Container Manager to launch the agent container. It passes the user's task prompt and required configuration as input. The agent returns structured JSON containing the final answer, execution status, tool-call history, LLM attempts, and execution duration. The Container Manager collects this result and the Scheduler updates the database.

### 2. List 3 things that can go wrong when an agent runs in a worker. How does your code handle them?

1. **LLM/API failure:** The Gemini API might be unavailable or return an error. My implementation retries LLM requests up to four attempts using exponential backoff delays of 1, 2, and 4 seconds. If all attempts fail, execution returns a failure status.

2. **Tool failure:** A tool might fail while executing or an external service might be unavailable. My `tools_node` catches exceptions and returns the error as a ToolMessage to the LLM, allowing it to attempt recovery.

3. **Infinite execution:** The agent might repeatedly request tools without producing a final answer. My LangGraph workflow enforces a maximum of 6 LLM steps and routes execution to a limit node when this limit is reached. A 60-second overall timeout is also configured.

### 3. Which parts of your agent would you change so that 10 of them can run in parallel without affecting each other?

I would run each agent execution inside a separate Docker container managed by the Container Manager. Each execution would have its own independent AgentState, messages, tool-call history, and execution limits. I would avoid shared mutable global variables and use unique task IDs to associate results with the correct execution. The Scheduler could distribute tasks among multiple workers while Docker resource limits prevent one agent from consuming resources needed by others.