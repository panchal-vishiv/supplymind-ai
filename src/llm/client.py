from langchain_openai import ChatOpenAI

from config.settings import settings


class LLMClient:
    _llm = None

    @classmethod
    def get_llm(cls):
        if cls._llm is None:

            print("KEY:", settings.OPENROUTER_API_KEY[:15])
            print("MODEL:", settings.OPENROUTER_MODEL)
            print("BASE_URL:", settings.OPENROUTER_BASE_URL)

            cls._llm = ChatOpenAI(
                api_key=settings.OPENROUTER_API_KEY,
                base_url=settings.OPENROUTER_BASE_URL,
                model=settings.OPENROUTER_MODEL,
                temperature=settings.AGENT_TEMPERATURE,
                max_tokens=1500,
                timeout=settings.AGENT_TIMEOUT,
            )

        return cls._llm


llm = LLMClient.get_llm()
