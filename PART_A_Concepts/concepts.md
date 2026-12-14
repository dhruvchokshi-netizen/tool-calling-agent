# PART-A: Concept Questions

## 1. What is the difference between (a) a plain LLM call, (b) an LLM with tools, and (c) an AI agent? Give one example task that needs (c).

### ANS

A **Plain LLM** takes user input and generates a response based on its trained knowledge, without interacting with external tools.

An **LLM with Tools** has access to external tools such as calculators, APIs, and databases, which it can request when needed. However, the actual execution of these tools is handled by the application code.

An **AI Agent** goes beyond a single tool call by following a continuous loop of reasoning, planning, executing actions, observing results, and deciding the next step until the given task is completed.

For example, researching a laptop, comparing prices across websites, and recommending the best option requires an AI agent.

---

## 2. Explain Agentic AI vs AI Agent as covered in Module 1.

### ANS

**Agentic AI** refers to the broader concept of designing AI systems that can autonomously achieve goals through reasoning, planning, decision-making, and taking actions. It describes the capabilities and behaviour of an AI system.

An **AI Agent** is the actual software system that implements these capabilities. It receives a goal, decides what actions to take, uses tools when required, observes the results, and continues until the task is completed.

In simple terms, Agentic AI is the broader approach, whereas an AI Agent is a practical implementation of that approach.

---

## 3. In LangGraph, define State, Node, Edge, Conditional Edge in one line each. Then say which part of your own agent each one maps to.

### ANS

In LangGraph:

- **State:** A shared data structure that stores information about the agent's current execution, such as messages and tool results.
- **Node:** A function that performs a specific task and can update the state.
- **Edge:** A connection that defines the flow of execution from one node to another.
- **Conditional Edge:** An edge that determines the next node based on a condition or the current state.

In our tool-calling agent, the State stores conversation messages and tool results, Nodes represent the LLM and tool execution functions, Edges connect these functions, and Conditional Edges decide whether the agent should execute a tool or return a final response.

---

## 4. Why do we model agents as a graph with a loop instead of a straight chain of steps?

### ANS

We model agents as graphs with loops instead of straight chains because an agent needs to make dynamic decisions based on the results of its previous actions.

A straight chain follows a fixed sequence of steps, whereas a graph allows conditional branching and looping.

For example, an LLM may request a tool, our code executes it, and the result is passed back to the LLM. The LLM can then decide whether to call another tool or provide the final response.

This iterative process allows agents to handle tasks that require multiple tool calls and decisions.

---

## 5. Who actually executes the tool: the LLM or your code?

### ANS

In tool calling, the LLM does not actually execute the tool. Instead, it returns a structured tool-call request containing the tool's name and the required arguments.

Our application code receives this request, identifies the corresponding function, and executes it.

The tool's output is then sent back to the LLM as a tool message. The LLM processes this result and generates the final response to the user.

Therefore, the LLM decides which tool to call, while our code is responsible for executing it.

---

## 6. Why is a maximum-step limit essential for any agent loop?

### ANS

A maximum-step limit restricts the number of iterations an agent can perform during its execution.

It is essential because an agent might get stuck in an infinite loop, repeatedly calling tools without producing a final answer.

The limit prevents unnecessary API costs, excessive resource consumption, and endless execution.

In a production environment, without this limit, a worker could remain occupied indefinitely, consuming resources and preventing it from handling other requests.

Therefore, a maximum-step limit ensures controlled and reliable agent execution.

---

## 7. What does a reducer such as `add_messages` do in the state, and what would break without one?

### ANS

A reducer defines how updates to a particular field in the LangGraph state are applied.

The `add_messages` reducer is specifically used for the messages list. It appends new messages to the existing conversation history while preserving previous messages and can also update existing messages using their IDs.

Without this reducer, the default behaviour would replace the existing message list with the new update, potentially causing previous conversation history to be lost.

This would prevent the agent from maintaining proper conversational context.

---

## 8. Why do we pass tool errors back to the LLM as a message instead of letting the program crash?

### ANS

Tool errors are passed back to the LLM as messages instead of crashing the program because it allows the agent to handle failures gracefully.

When a tool encounters an error, our code sends the error information back to the LLM, allowing it to understand what went wrong and decide what to do next.

It may retry the operation, correct the arguments, use an alternative tool, or inform the user about the failure.

This makes the agent more robust and fault-tolerant, preventing minor tool failures from terminating the entire execution.

---