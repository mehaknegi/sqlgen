import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import pytest
from validator import UnsafeQueryError, validate_sql


def test_select_is_allowed_and_limited():
    assert validate_sql("SELECT * FROM employees").endswith("LIMIT 100")


@pytest.mark.parametrize("bad", [
    "DROP TABLE employees", "DELETE FROM employees",
    "SELECT 1; DROP TABLE employees", "SELECT * FROM employees -- x",
    "UPDATE employees SET salary=0", "PRAGMA table_info(employees)", ""])
def test_unsafe_queries_are_blocked(bad):
    with pytest.raises(UnsafeQueryError):
        validate_sql(bad)
