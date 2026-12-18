"""Sample database: create it once, then only ever open it READ-ONLY."""
import os
import sqlite3

DB_PATH = os.path.join("/tmp", "sample.db")  # /tmp is the only writable place on Vercel

SCHEMA_SQL = """
CREATE TABLE departments (id INTEGER PRIMARY KEY, name TEXT);
CREATE TABLE employees (
    id INTEGER PRIMARY KEY, name TEXT, dept_id INTEGER,
    salary INTEGER, city TEXT, hire_year INTEGER,
    FOREIGN KEY (dept_id) REFERENCES departments(id));
CREATE TABLE projects (
    id INTEGER PRIMARY KEY, title TEXT, dept_id INTEGER, budget INTEGER,
    FOREIGN KEY (dept_id) REFERENCES departments(id));
INSERT INTO departments VALUES (1,'Engineering'),(2,'Sales'),(3,'HR'),(4,'Finance');
INSERT INTO employees VALUES
 (1,'Aarav',1,95000,'Delhi',2019),(2,'Mehak',1,88000,'Chandigarh',2021),
 (3,'Riya',2,60000,'Mumbai',2020),(4,'Kabir',2,65000,'Delhi',2018),
 (5,'Sana',3,52000,'Pune',2022),(6,'Vikram',4,78000,'Mumbai',2017),
 (7,'Neha',1,102000,'Bangalore',2016),(8,'Arjun',4,71000,'Delhi',2023);
INSERT INTO projects VALUES
 (1,'Chatbot',1,500000),(2,'Website',1,200000),
 (3,'Q4 Campaign',2,150000),(4,'Audit',4,90000);
"""


def init_db() -> None:
    """Build the database file if it does not exist yet."""
    if os.path.exists(DB_PATH):
        return
    conn = sqlite3.connect(DB_PATH)
    conn.executescript(SCHEMA_SQL)
    conn.commit()
    conn.close()


def get_schema_text() -> str:
    """Human-readable schema (this is what an LLM prompt would receive)."""
    return ("departments(id, name)\n"
            "employees(id, name, dept_id, salary, city, hire_year)\n"
            "projects(id, title, dept_id, budget)")
