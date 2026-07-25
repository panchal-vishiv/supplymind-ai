from src.llm.client import llm
from .prompts import SYSTEM_PROMPT, USER_PROMPT


class RAGGenerator:
    def __init__(self):
        self.llm = llm

    def generate(
        self,
        question: str,
        documents,
    ) -> str:
        context = "\n\n".join(
            doc.page_content for doc in documents
        )

        prompt = (
            f"{SYSTEM_PROMPT}\n\n"
            + USER_PROMPT.format(
                context=context,
                question=question,
            )
        )

        response = self.llm.invoke(prompt)

        return response.content
