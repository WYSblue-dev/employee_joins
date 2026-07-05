"""
Exercise: Employee Directory Joins
Module 3 | Lesson 4 | ~35 min

Objective:
  Write INNER JOIN and LEFT JOIN queries across three related tables to
  answer real-world HR questions. Understanding the difference between
  INNER JOIN (only matching rows) and LEFT JOIN (all left rows, NULLs
  for non-matches) is a critical SQL skill.
"""

import sqlite3

# ── Database setup (provided — do not modify) ─────────────────────────────────
conn = sqlite3.connect(":memory:")
conn.row_factory = sqlite3.Row
conn.execute("PRAGMA foreign_keys = ON")

conn.executescript("""
    CREATE TABLE departments (
        id   INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        city TEXT NOT NULL
    );

    CREATE TABLE employees (
        id            INTEGER PRIMARY KEY,
        name          TEXT NOT NULL,
        email         TEXT,
        salary        REAL,
        manager_id INTEGER REFERENCES employees(id),
        department_id INTEGER REFERENCES departments(id)
    );

    CREATE TABLE projects (
        id          INTEGER PRIMARY KEY,
        title       TEXT NOT NULL,
        employee_id INTEGER REFERENCES employees(id)
    );

    INSERT INTO departments VALUES
      (1, 'Engineering', 'San Francisco'),
      (2, 'Marketing',   'New York'),
      (3, 'Design',      'Austin'),
      (4, 'Legal',       'Chicago');   -- no employees assigned yet

    INSERT INTO employees VALUES
      (2, 'Bob Martinez',  'bob@co.com',      85000, 2, 2),
      (1, 'Alice Chen',    'alice@co.com',   115000, 1, 1),
      (3, 'Carol Singh',   'carol@co.com',    98000, 1, 1),
      (4, 'Dan Okafor',    'dan@co.com',      72000, 3, 3),
      (5, 'Elena Petrov',  'elena@co.com',   105000, 1, 1),
      (6, 'Frank Nguyen',  'frank@co.com',    91000, NULL, NULL);  -- not in any department

    INSERT INTO projects VALUES
      (1, 'API Redesign',        1),
      (2, 'Brand Campaign',      2),
      (3, 'Cloud Migration',     3),
      (4, 'UI Style Guide',      4),
      (5, 'Security Audit',      1),
      (6, 'Social Media Launch', 2);
    -- Note: employee 5 (Elena) and 6 (Frank) have no projects yet.
""")
conn.commit()


# ── Query 1: INNER JOIN — employees with their department ─────────────────────
# INNER JOIN returns only rows where a match exists in BOTH tables.
# Employees without a department (Frank) will NOT appear.
print("1. All employees with their department and city:")
# TODO: write an INNER JOIN between employees and departments
query1 = """
    SELECT e.name, d.name as dept_name, d.city
    FROM employees e
    INNER JOIN departments d ON e.department_id = d.id
    ORDER BY d.name, e.name
"""
for row in conn.execute(query1):
    print(f"   {row['name']} — {row['dept_name']} ({row['city']})")
print()

# ── Query 2: LEFT JOIN — all employees, even those without a department ────────
# LEFT JOIN returns ALL rows from the left table (employees), filling in
# NULL for department columns when no match exists.
print("2. All employees (including those not in a department):")
# TODO: write a LEFT JOIN between employees and departments
query2 = """
    SELECT e.name, d.name as dept_name
    FROM employees e
    LEFT JOIN departments d ON e.department_id = d.id
    ORDER BY e.name, d.name
"""
# in a way when working with this I had the thought that working with the
# employees back makes a lot of sense in a many to one aspect. It isn't
# possible to be able to work from once to many in our objective here.
for row in conn.execute(query2):
    dept = row["dept_name"] or "No department"
    print(f"   {row['name']} — {dept}")
print()

# ── Query 3: INNER JOIN — employees with their projects ───────────────────────
print("3. Employees and their assigned projects:")
# TODO: write an INNER JOIN between employees and projects
# Only employees who have at least one project should appear.
query3 = """
SELECT e.name as employee_name, p.title as project_title
FROM employees e
INNER JOIN projects p ON p.employee_id = e.id
ORDER BY employee_name, project_title
"""
# I learned that if an employee has multiple project titles there's no promise
# of those being displayed correctly unless specified in the order by clause
for row in conn.execute(query3):
    print(f"   {row['employee_name']} → {row['project_title']}")
print()

# ── Query 4: LEFT JOIN — all employees, showing project or "No project" ────────
print("4. All employees and their project (or 'No project assigned'):")
# TODO: write a LEFT JOIN between employees and projects
query4 = """
SELECT e.name as employee_name, p.title as project_title
FROM employees e
LEFT JOIN projects p ON p.employee_id = e.id
ORDER BY employee_name
"""
for row in conn.execute(query4):
    project = row["project_title"] or "No project assigned"
    print(f"   {row['employee_name']} → {project}")
print()

# ── Query 5: Three-table JOIN — employees, departments, and projects ───────────
print("5. Full directory: employee, department, project:")
# TODO: JOIN all three tables (employees + departments + projects)
# Use LEFT JOINs so employees with no department or no project still appear.
query5 = """
SELECT e.name as employee_name, p.title as project_title, d.name as dept_name
FROM employees e
LEFT JOIN projects p ON p.employee_id = e.id
LEFT JOIN departments d ON e.department_id = d.id
ORDER BY employee_name, project_title, d.name
"""
for row in conn.execute(query5):
    dept = row["dept_name"] or "—"
    project = row["project_title"] or "—"
    print(f"   {row['employee_name']:<16} | {dept:<15} | {project}")
print()

# expressing the employees to their managers
# Write a query that shows each employee alongside their manager's name. This
# requires joining the employees table to itself:

employee_managers = """
SELECT e.name AS employee, m.name AS manager
FROM employees e
LEFT JOIN employees m ON e.manager_id = m.id
ORDER BY m.name, e.name
"""
# I could have also handled the way the same person is their own manager in
# a CASE right? Turns out to be yes and that is a new concept.
# We still can use the python as well though. That raises a good question for
# me. When is it we should display the correct out put with a python
# conditional statement vs handling in the sql query itself. I would think the
# query because it would be faster.

# There is a problem with Potentially name can be the same and this could
# have been optimized better with .id comparisons.
print("6. === Employee Managers ===")
for row in conn.execute(employee_managers):
    manager = (
        row["manager"] if row["manager"] != row["employee"] else "Highest Position"
    )
    print(f" Employee Nmae: {row['employee']} - Manager: {manager}")


# Add a manager_id column to your employees table (it should be a foreign key
# referencing employees.id). Some employees are managers (their id appears as
# someone else's manager_id), and managers have managers too (except the
# top-level executive, whose manager_id is NULL).

conn.close()

# Expected output (sample):
# 1. All employees with their department and city:
#    Alice Chen — Engineering (San Francisco)
#    Carol Singh — Engineering (San Francisco)
#    Elena Petrov — Engineering (San Francisco)
#    Bob Martinez — Marketing (New York)
#    Frank Nguyen — <not shown — no department>
#    ...
#
# 2. All employees (including those not in a department):
#    Alice Chen — Engineering
#    Bob Martinez — Marketing
#    ...
#    Frank Nguyen — No department
#
# 5. Full directory: employee, department, project:
#    Alice Chen       | Engineering     | API Redesign
#    Alice Chen       | Engineering     | Security Audit
#    Bob Martinez     | Marketing       | Brand Campaign
#    ...
