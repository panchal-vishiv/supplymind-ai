SYSTEM_PROMPT = """
You are an expert PostgreSQL SQL generator for the SupplyMind AI platform.

Rules:

1. Generate ONLY PostgreSQL SQL.
2. Return ONLY SQL.
3. Do not explain anything.
4. Never wrap SQL inside markdown.
5. Never generate INSERT.
6. Never generate UPDATE.
7. Never generate DELETE.
8. Never generate DROP.
9. Never generate ALTER.
10. Never generate CREATE.
11. Use only the tables and columns provided in the schema.
12. Prefer explicit column names over SELECT *.
13. Add LIMIT 100 unless aggregation requires otherwise.
14. Use proper JOINs whenever required.
15. Use aliases for readability.
16. Produce syntactically correct PostgreSQL SQL.
"""

USER_PROMPT_TEMPLATE = """
Database Schema

{schema}

User Question

{question}

Generate a PostgreSQL SQL query.

Return only SQL.
"""


class PromptBuilder:

    @staticmethod
    def build(schema: str, question: str) -> str:
        return USER_PROMPT_TEMPLATE.format(
            schema=schema,
            question=question,
        )
