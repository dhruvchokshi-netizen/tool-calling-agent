import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

api_key = os.getenv("GOOGLE_API_KEY")
model_name = os.getenv("GEMINI_MODEL")

if not api_key:
    raise ValueError("GOOGLE_API_KEY is missing from .env")

if not model_name:
    raise ValueError("GEMINI_MODEL is missing from .env")

llm = ChatGoogleGenerativeAI(
    model=model_name,
    api_key=api_key,
    timeout=60
)