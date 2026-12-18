"""Flask app: question -> SQL -> safety checks -> execute -> explain."""
from flask import Flask, jsonify, render_template, request

from db import get_schema_text, init_db
from executor import run_query
from explain import explain
from generator import generate_sql
from validator import UnsafeQueryError, validate_sql

app = Flask(__name__)
init_db()


@app.get("/")
def index():
    return render_template("index.html", schema=get_schema_text())


@app.post("/api/query")
def query():
    question = (request.get_json(silent=True) or {}).get("question", "").strip()
    if not question:
        return jsonify(error="Please type a question."), 400
    try:
        sql = generate_sql(question)
    except ValueError as exc:
        return jsonify(error=str(exc)), 400
    try:
        safe_sql = validate_sql(sql)
        columns, rows = run_query(safe_sql)
    except UnsafeQueryError as exc:
        return jsonify(sql=sql, blocked=True, error=f"Blocked: {exc}"), 403
    except Exception as exc:  # database errors (denied operation, bad SQL...)
        return jsonify(sql=sql, error=f"Database error: {exc}"), 400
    return jsonify(sql=sql, columns=columns, rows=rows,
                   explanation=explain(question, columns, rows))


if __name__ == "__main__":
    app.run(debug=True)
