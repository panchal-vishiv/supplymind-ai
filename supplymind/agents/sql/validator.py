"""Conservative allowlist for generated analytics queries."""

import sqlglot
from sqlglot import exp

TABLES = {"orders", "shipments", "inventory", "financial_transactions"}
FUNCTIONS = {
    "COUNT",
    "AVG",
    "SUM",
    "MIN",
    "MAX",
    "ROUND",
    "LOWER",
    "UPPER",
    "ABS",
    "COALESCE",
    "NULLIF",
    "CAST",
    "DATE_TRUNC",
    "TIMESTAMP_TRUNC",
    "DATE",
    "EXTRACT",
    "STRFTIME",
    "TIME_TO_STR",
    "SUBSTRING",
    "LENGTH",
    "IF",
    "CASE",
    "RANK",
    "ROW_NUMBER",
}


class SQLValidator:
    @staticmethod
    def validate(query, dialect="postgres"):
        try:
            statements = sqlglot.parse(query, read=dialect)
            if len(statements) != 1 or not isinstance(statements[0], exp.Select):
                return False, "Expected one SELECT."
            tree = statements[0]
            if tree.find(exp.Into, exp.Lock, exp.DML, exp.DDL, exp.Command):
                return False, "Read-only queries only."
            aliases = {c.alias for c in tree.find_all(exp.CTE)}
            tables = list(tree.find_all(exp.Table))
            if not tables or any(
                t.db or t.catalog or t.name not in TABLES | aliases for t in tables
            ):
                return False, "Use only business tables."
            for f in tree.find_all(exp.Func):
                name = f.name.upper() if isinstance(f, exp.Anonymous) else f.sql_name()
                if name not in FUNCTIONS:
                    return False, "Unsupported function."
            return True, "OK"
        except (sqlglot.errors.SqlglotError, ValueError, RecursionError):
            return False, "Invalid SQL."
