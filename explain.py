"""Turn a result set into a short plain-English explanation."""


def explain(question: str, columns: list, rows: list) -> str:
    if not rows:
        return "The query ran successfully but returned no rows."
    if len(rows) == 1 and len(columns) == 1:
        return f"The answer to '{question}' is {rows[0][0]}."
    first = ", ".join(f"{c}={v}" for c, v in zip(columns, rows[0]))
    return (f"The query returned {len(rows)} row(s) with columns "
            f"{', '.join(columns)}. The first row is: {first}.")
