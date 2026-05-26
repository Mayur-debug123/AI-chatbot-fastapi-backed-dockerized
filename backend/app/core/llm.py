from langchain_openai import ChatOpenAI

from app.core.config import OPENAI_API_KEY


def get_llm():
    if not OPENAI_API_KEY:
        raise ValueError("OPENAI_API_KEY is not set")
    return ChatOpenAI(model="gpt-4o-mini", api_key=OPENAI_API_KEY, temperature=0)
