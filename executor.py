"""Layers 2 and 3 of safety: read-only connection + SQLite authorizer."""
import sqlite3
from db import DB_PATH

ALLOWED_ACTIONS = {sqlite3.SQLITE_SELECT, sqlite3.SQLITE_READ,
                   sqlite3.SQLITE_FUNCTION, sqlite3.SQLITE_RECURSIVE}


def _authorizer(action, arg1, arg2, db_name, source):
    """SQLite calls this for every operation; deny anything but reads."""
    return sqlite3.SQLITE_OK if action in ALLOWED_ACTIONS else sqlite3.SQLITE_DENY


def run_query(sql: str):
    """Execute a validated query; return (column_names, rows)."""
    conn = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)  # read-only file
    conn.set_authorizer(_authorizer)                              # read-only ops
    try:
        cur = conn.execute(sql)
        columns = [c[0] for c in cur.description]
        return columns, cur.fetchall()
    finally:
        conn.close()
