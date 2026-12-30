import os
from functools import lru_cache

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

load_dotenv()


@lru_cache
def get_model():
    key = os.getenv("OPENROUTER_API_KEY")
    if not key:
        raise ValueError("Configure OPENROUTER_API_KEY")
    return ChatOpenAI(
        api_key=key,
        base_url=os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1"),
        model=os.getenv("OPENROUTER_MODEL", "openai/gpt-4o-mini"),
        temperature=0,
        timeout=45,
        max_retries=1,
        max_tokens=1500,
    )


class LazyModel:
    def invoke(self, *args, **kwargs):
        return get_model().invoke(*args, **kwargs)


llm = LazyModel()
