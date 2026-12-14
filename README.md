# Tool-Calling AI Agent

A command-line AI agent built using **Python, LangGraph, and Google Gemini**. The agent can understand user requests, decide which tools to use, execute them, recover from tool failures, and return structured JSON output.

## Features

- **LLM Integration:** Uses Google Gemini through LangChain.
- **Tool Calling:** Supports three tools:
  - `calculator`: Evaluates mathematical expressions safely.
  - `text_stats`: Calculates word count, character count, and most frequent words.
  - `flaky_lookup`: Simulates an unreliable information lookup service.
- **State Management:** Uses LangGraph to maintain conversation messages, execution steps, and tool-call history.
- **Error Recovery:** Tool errors are returned to the LLM, allowing it to retry or recover.
- **Retry Mechanism:** LLM requests use exponential backoff with delays of 1, 2, and 4 seconds.
- **Step Limiting:** The agent stops after a maximum of 6 LLM steps.
- **Timeout:** Configured with a 60-second execution time limit.
- **CLI Interface:** Accepts user prompts through command-line arguments.
- **JSON Output:** Returns structured results and appropriate exit codes.

## Project Structure

```text
PART_B_Agent/
│
├── .venv/
├── .env
├── .gitignore
├── requirements.txt
├── model.py
├── agent.py
├── tools.py
├── state.py
├── nodes.py
├── graph.py
├── test_node.py
└── print_graph.py
```

## Setup and Installation

### 1. Clone the repository

```bash
git clone <your-repository-url>
cd PART_B_Agent
```

### 2. Create and activate a virtual environment

```bash
python -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project directory:

```env
GOOGLE_API_KEY=your_gemini_api_key
GEMINI_MODEL=your_gemini_model_name
```

The API key can be obtained from Google AI Studio.

## Running the Agent

Run the agent using:

```bash
python agent.py "Your prompt here"
```

The agent processes the request and prints a JSON response containing:

- `task`: Original user prompt.
- `status`: Execution status.
- `answer`: Final response from the LLM.
- `steps`: Tools executed, their arguments, and results.
- `llm_attempts`: Number of LLM attempts.
- `duration_sec`: Total execution time.

## Test Runs

### Test 1: Calculator

**Command:**

```bash
python agent.py "What is (1250 * 18) / 6 + 77?"
```

**Output:**

```json
{
  "status": "SUCCESS",
  "answer": "The result of the expression is 3827.",
  "steps": [
    {
      "tool": "calculator",
      "args": {
        "expression": "(1250 * 18) / 6 + 77"
      },
      "ok": true,
      "result": {
        "result": 3827.0
      }
    }
  ]
}
```

### Test 2: Text Statistics

**Command:**

```bash
python agent.py "Give me the word statistics for: 'agents call tools and tools return results to agents'"
```

**Output:**

```json
{
  "status": "SUCCESS",
  "answer": "Here are the word statistics...",
  "steps": [
    {
      "tool": "text_stats",
      "args": {
        "text": "agents call tools and tools return results to agents"
      },
      "ok": true,
      "result": {
        "word_count": 9,
        "character_count": 52,
        "top_words": [
          ["agents", 2],
          ["tools", 2],
          ["call", 1]
        ]
      }
    }
  ]
}
```

### Test 3: Tool Chaining and Error Recovery

**Command:**

```bash
python agent.py "Look up the topic 'docker' and tell me how many words your answer has."
```

**Output (successful lookup):**

```json
{
  "status": "SUCCESS",
  "answer": "Docker is a platform for developing, shipping, and running applications in containers.\n\nMy answer has 12 words.",
  "steps": [
    {
      "tool": "flaky_lookup",
      "ok": true
    },
    {
      "tool": "text_stats",
      "ok": true,
      "result": {
        "word_count": 12
      }
    }
  ]
}
```

The lookup tool can randomly fail to simulate an unreliable external service. When this happens, the error is passed back to the LLM, which can retry the tool call.

A successful recovery was also tested:

1. First lookup attempt failed.
2. The error was returned to the LLM.
3. The LLM retried the lookup.
4. The second attempt succeeded.
5. The text statistics tool calculated the word count.

## Graph Architecture

The LangGraph workflow consists of three nodes:

- **LLM Node:** Processes messages and decides whether tools are required.
- **Tools Node:** Executes requested tools and returns their results.
- **Limit Node:** Handles maximum-step termination.

The workflow:

```text
START
  |
  v
LLM Node
  |
  v
Check for tool calls
  |
  +---- Tool call exists ----> Tools Node
  |                               |
  |                               v
  |                            LLM Node
  |
  +---- No tool call ----------> END
  |
  +---- Maximum steps reached -> Limit Node
                                      |
                                      v
                                     END
```

## Error Handling

- Tool execution errors are caught and returned as tool messages.
- The LLM can use the error information to attempt recovery.
- LLM API requests are retried up to four attempts using exponential backoff.
- The agent enforces a maximum of 6 LLM steps.
- The CLI returns a non-zero exit code when execution fails or the step limit is reached.

## Exit Codes

| Exit code | Meaning |
|---|---|
| `0` | Successful execution |
| `1` | Missing prompt, execution failure, timeout, or maximum steps reached |

## Technologies Used

- Python
- LangGraph
- LangChain
- Google Gemini API
- python-dotenv