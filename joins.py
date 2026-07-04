# Learning objective.
# Use aggregate functions to be able to summarize data quickly
# Group results with groupby and filter groups with having
# Write subqueries to build multi-step queries
# Know when to use a subquery vs a join

import sqlite3

# memory here is the reason this is temporary
connection = sqlite3.connect(":memory:")

# need the cursor object to be able to perform database operations
cursor = connection.cursor()
# Build the habit to execute the pragma for foreign_keys set to "ON"
cursor.execute("PRAGMA foreign_keys = ON")

# THE BIG FIVE AGGS

# 1. how many customers?
count = "SELECT COUNT(*) FROM customers;"
# how many customers have email addresses?
"SELECT COUNT(email) FROM customers;"  # ignores NULL

# 2. total revenue form all orders
sum = "SELECT SUM(total) FROM orders;"

# 3. AVG() calculates the avg of numeric values
avg = "SELECT AVG(price) FROM products;"

# 4/5. MIN/MAX find the smallest and largest values.
# cheapest and most exspensive product
min_max = "SELECT MIN(price), MAX(price) FROM products;"

# GROUP BY — Aggregating Per Category
# average salary per department
"""
SELECT department, AVG(salary)
FROM employees
GROUP BY departments;
"""
# This splits emplyees into groups by department, then calculates the average
# salary within each group. one row per department not emplyee
# every column in SELECT must either be in GROUP BY or wrapped in an aggregate
# function. This makes sense if you think about it — if you're grouping by '
# 'department and showing one row per department, which specific employee name '
# 'would you show? There's no single answer, so you can only show things that are
# the same for the whole group (the department name) or computed from the group
# (the average salary).

# HAVING - filtering groups
# WHERE filters individual rows before grouping.
# The execution order in a SQL query is:

# HAVING does the oppisite. filters the groups after grouping

# The execution order in a SQL query is:

# FROM — pick the table
# WHERE — filter individual rows
# GROUP BY — organize into groups
# HAVING — filter groups
# SELECT — choose columns and compute aggregates
# ORDER BY — sort
# LIMIT — cap the results
# Understanding this order helps you know which clause to use where.

# Subqueries - Queries inside queries
# A subquery is a SELECT statement nested inside another query. It runs first,
# and its result is used by the outer query.
"""
SELECT name, salary FROM employees
WHERE salary > (SELECT AVG(salary) FROM employees);
"""
# Take note the we use the aggregate function avg in our subquery
# we are selecting the colums name and salary from the employees table
# we then use the where clause to use a comparison operation where we look
# for a result that is a salary greater than the average. We use the next query
# for the comparison process. In paraenthesis we select the avg(salary) from
# the employees table. Again that is a aggregate function whos purpose finds
# the average of the salaries. So the inside query runs first; then the outter
# condition query. So the result is only data that is a salary greater than the
# average.

# -- Find customers who have placed at least one order
"""
SELECT name FROM customers
WHERE id IN (SELECT DISTINCT customer_id FROM orders);
"""
# This an example of where the table is using the id to identify the correct
# name that HAVE placed orders
# DISTINCT here is like a unique constraint. Removes dupicates. If one person
# had multiple orders it doesn't crowd with a person who has 100 orders

# Subqery vs JOIN
# Often you can write the same logic as either a subquery or a join. "Customers"
# "who have orders" could be:

# -- Subquery approach
"""
SELECT name FROM customers
WHERE id IN (SELECT customer_id FROM orders);
"""

# -- Join approach
# notice the use of the single character after the table for variable
# assignment in a way. This is why this looks different from the video we
# watched
"""
SELECT DISTINCT c.name
FROM customers c
INNER JOIN orders o 
ON c.id = o.customer_id;
"""

# if we had used a LEFT JOIN it would show all customers but with the customers
# who didn't acutally have an order it would fill those with the SQL NULL value
# Just a refresher NULL is the special database value that states no value is
# present in that row and colum.


# Both return the same result. Joins are generally preferred for performance and
# readability when you're combining data from multiple tables. Subqueries shine
# when you need to use an aggregate result as a filter, or when the logic is
# clearer as a nested question.


connection.close()
