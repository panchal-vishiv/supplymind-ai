import re


class SQLValidator:
    """
    Validates SQL queries before execution.
    """

    FORBIDDEN_KEYWORDS = {
        "DROP",
        "DELETE",
        "UPDATE",
        "INSERT",
        "ALTER",
        "CREATE",
        "TRUNCATE",
        "EXECUTE",
        "MERGE",
        "GRANT",
        "REVOKE",
        "COPY",
        "CALL",
    }

    @classmethod
    def validate(cls, query: str) -> tuple[bool, str]:
        """
        Returns (is_valid, message).
        """

        query = query.strip()

        if not query:
            return False, "Empty query."

        # Only allow SELECT or WITH queries
        if not re.match(r"^(SELECT|WITH)\b", query, re.IGNORECASE):
            return False, "Only SELECT/WITH queries are allowed."

        # Prevent multiple statements
        statements = [s.strip() for s in query.split(";") if s.strip()]
        if len(statements) > 1:
            return False, "Multiple SQL statements are not allowed."

        upper_query = query.upper()

        for keyword in cls.FORBIDDEN_KEYWORDS:
            if re.search(rf"\b{keyword}\b", upper_query):
                return False, f"Forbidden keyword detected: {keyword}"

        return True, "Query is valid."
