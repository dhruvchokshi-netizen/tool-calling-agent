
import ast
import operator
import re
import random
from collections import Counter
from langchain_core.tools import tool


# Allowed mathematical operations
OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.Mod: operator.mod,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos
}


@tool
def calculator(expression: str):
    """
    Safely evaluates a mathematical expression.
    """
    try:
        tree = ast.parse(expression, mode="eval")

        def evaluate(node):

            # Numbers
            if isinstance(node, ast.Constant) and type(node.value) in (int, float):
                return node.value

            # Binary operations: +, -, *, /, **, %
            elif isinstance(node, ast.BinOp):
                op_type = type(node.op)

                if op_type not in OPERATORS:
                    raise ValueError("Unsupported operator")

                left = evaluate(node.left)
                right = evaluate(node.right)

                if op_type is ast.Pow and abs(right) > 100:
                    raise ValueError("Exponent too large")

                return OPERATORS[op_type](left, right)

            # Unary operations: +x, -x
            elif isinstance(node, ast.UnaryOp):
                op_type = type(node.op)

                if op_type not in OPERATORS:
                    raise ValueError("Unsupported operator")

                return OPERATORS[op_type](evaluate(node.operand))

            else:
                raise ValueError("Invalid mathematical expression")

        result = evaluate(tree.body)
        return {"result": result}

    except Exception as e:
        return {"error": str(e)}


@tool
def text_stats(text: str):
    """
    Calculates basic statistics about a text.
    """

    # Extract words, ignoring punctuation and case
    words = re.findall(r"\b\w+\b", text.lower())

    # Count word frequencies
    frequency = Counter(words)

    return {
        "word_count": len(words),
        "character_count": len(text),
        "top_words": frequency.most_common(3)
    }


@tool
def flaky_lookup(topic: str):
    """
    Simulates an unreliable external lookup service.
    """

    knowledge = {
        "python": "Python is a high-level programming language.",
        "langgraph": "LangGraph is a framework for building stateful AI agents.",
        "gemini": "Gemini is Google's family of AI models.",
        "docker": "Docker is a platform for developing, shipping, and running applications in containers."
    }

    if random.random() < 0.3:
        raise RuntimeError("Lookup service temporarily unavailable. Please retry.")

    result = knowledge.get(topic.lower())

    if result is None:
        raise ValueError(f"No information found for topic: {topic}")

    return result
