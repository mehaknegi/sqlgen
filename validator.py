"""Layer 1 of safety: static check of the generated SQL text."""
import re

FORBIDDEN = ["insert", "update", "delete", "drop", "alter", "create", "replace",
             "truncate", "attach", "detach", "pragma", "vacuum", "reindex"]
MAX_ROWS = 100


class UnsafeQueryError(Exception):
    """Raised when a query is not a plain read-only SELECT."""


def validate_sql(sql: str) -> str:
    """Return a cleaned, row-limited query or raise UnsafeQueryError."""
    cleaned = sql.strip().rstrip(";").strip()
    if not cleaned:
        raise UnsafeQueryError("Empty query.")
    if ";" in cleaned:
        raise UnsafeQueryError("Multiple statements are not allowed.")
    if "--" in cleaned or "/*" in cleaned:
        raise UnsafeQueryError("SQL comments are not allowed.")
    if not re.match(r"^(select|with)\b", cleaned, re.IGNORECASE):
        raise UnsafeQueryError("Only SELECT queries are allowed.")
    for word in FORBIDDEN:
        if re.search(rf"\b{word}\b", cleaned, re.IGNORECASE):
            raise UnsafeQueryError(f"Forbidden keyword: {word.upper()}")
    # Cap the result size by wrapping the query.
    return f"SELECT * FROM ({cleaned}) LIMIT {MAX_ROWS}"
