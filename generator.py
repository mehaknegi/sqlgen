"""Natural language -> SQL.

generate_sql() is the single entry point. Today it uses ordered pattern rules
over the known schema; an LLM (fine-tuned T5 / LoRA model) can replace the body
of this one function without touching the rest of the app.
"""
import re

# Each rule: (regex on the lower-cased question, function(match) -> SQL)
RULES = [
    (r"average salary (?:by|per|of each) department",
     lambda m: "SELECT d.name AS department, ROUND(AVG(e.salary),2) AS avg_salary "
               "FROM employees e JOIN departments d ON e.dept_id = d.id GROUP BY d.name"),
    (r"(?:how many|count|number of) employees (?:are )?in (\w+)",
     lambda m: "SELECT COUNT(*) AS employee_count FROM employees e "
               "JOIN departments d ON e.dept_id = d.id "
               f"WHERE LOWER(d.name) = '{m.group(1)}'"),
    (r"(?:how many|count|number of) employees",
     lambda m: "SELECT COUNT(*) AS employee_count FROM employees"),
    (r"average salary",
     lambda m: "SELECT ROUND(AVG(salary),2) AS avg_salary FROM employees"),
    (r"top (\d+) (?:highest paid|highest salary|paid)",
     lambda m: f"SELECT name, salary FROM employees ORDER BY salary DESC LIMIT {int(m.group(1))}"),
    (r"(?:highest paid|highest salary|maximum salary)",
     lambda m: "SELECT name, salary FROM employees ORDER BY salary DESC LIMIT 1"),
    (r"salary (?:greater|more|higher) than (\d+)",
     lambda m: f"SELECT name, salary FROM employees WHERE salary > {int(m.group(1))} ORDER BY salary DESC"),
    (r"hired (?:after|since) (\d{4})",
     lambda m: f"SELECT name, hire_year FROM employees WHERE hire_year > {int(m.group(1))} ORDER BY hire_year"),
    (r"employees (?:who )?(?:live |work )?in (?:the )?(?:city )?(delhi|mumbai|pune|bangalore|chandigarh)",
     lambda m: f"SELECT name, city FROM employees WHERE LOWER(city) = '{m.group(1)}'"),
    (r"employees (?:of|in|from) (?:the )?(\w+)(?: department)?",
     lambda m: "SELECT e.name, e.salary FROM employees e JOIN departments d "
               f"ON e.dept_id = d.id WHERE LOWER(d.name) = '{m.group(1)}'"),
    (r"total budget",
     lambda m: "SELECT SUM(budget) AS total_budget FROM projects"),
    (r"projects",
     lambda m: "SELECT p.title, p.budget, d.name AS department FROM projects p "
               "JOIN departments d ON p.dept_id = d.id ORDER BY p.budget DESC"),
    (r"departments",
     lambda m: "SELECT id, name FROM departments"),
    (r"(?:all|list|show) employees",
     lambda m: "SELECT id, name, salary, city FROM employees"),
]


def generate_sql(question: str) -> str:
    """Return a SQL string for the question, or raise ValueError if not understood."""
    q = question.lower().strip().rstrip("?.! ")
    for pattern, build in RULES:
        match = re.search(pattern, q)
        if match:
            return build(match)
    # Pass raw SQL through unchanged so the safety layers can be demonstrated live.
    if re.match(r"^\s*(select|with|insert|update|delete|drop|alter|pragma)\b", q):
        return question
    raise ValueError("Sorry, I could not understand that question.")
