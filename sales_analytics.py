import sqlite3

connection = sqlite3.connect(":memory:")
cursor = connection.cursor()
# set up the foreign_key for the database
cursor.execute("PRAGMA foreign_key = ON")

# real is the float type. null, text, integer, real, blob(bytes)
cursor.execute("""
CREATE TABLE IF NOT EXISTS products (
               id INTEGER PRIMARY KEY AUTOINCREMENT,
               name TEXT NOT NULL,
               category TEXT NOT NULL,
               price REAL NOT NULL
               )
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS orders (
               id INTEGER PRIMARY KEY AUTOINCREMENT,
               product_id INTEGER NOT NULL,
               quantity INTEGER NOT NULL,
               order_date TEXT NOT NULL,
               FOREIGN KEY (product_id) REFERENCES products(id)
               )
""")
# take note the association of the products to the orders table to share that
# realationship back to the table.

products = [
    ("Laptop", "Electronics", 999.99),
    ("Mouse", "Electronics", 29.99),
    ("Keyboard", "Electronics", 79.99),
    ("Desk Chair", "Furniture", 249.99),
    ("Standing Desk", "Furniture", 449.99),
    ("Monitor Light", "Accessories", 39.99),
    ("Webcam", "Accessories", 69.99),
    ("Headphones", "Accessories", 149.99),
]

# don't forget placeholder to be able to avoid sql injection.
cursor.executemany(
    """
INSERT OR IGNORE INTO products (name, category, price)
                VALUES (?, ?, ?)
""",
    products,
)

orders = [
    (1, 2, "2025-01-15"),
    (2, 5, "2025-01-16"),
    (3, 3, "2025-01-17"),
    (4, 1, "2025-01-20"),
    (5, 1, "2025-01-25"),
    (6, 4, "2025-02-01"),
    (1, 1, "2025-02-05"),
    (7, 2, "2025-02-10"),
    (2, 3, "2025-02-14"),
    (8, 1, "2025-02-20"),
    (3, 2, "2025-03-01"),
    (1, 3, "2025-03-05"),
    (6, 6, "2025-03-10"),
    (4, 2, "2025-03-12"),
    (7, 1, "2025-03-15"),
]

cursor.executemany(
    """
    INSERT INTO orders (product_id, quantity, order_date)
                   VALUES (?, ?, ?)
""",
    orders,
)
# when we create a commit we can think about it like django again. The way this
# works is when we have the table set up correctly how we want we make a
# migrate call. Then we makemigrations. To think about this in another manner
# is in association with the commit. The commit is what populates any changes
# data included. So for this to work as we anticipate we create a table
# then add data; then make a commit.
connection.commit()
print("Database ready?\n")

# total number of orders.
cursor.execute("SELECT COUNT(*) FROM orders")
# take note that the use of fetchone with the indexing here is new to us in the
# sense of using it with the aggregate count function.
# this is convienient
# Also we only need the one as the returned value is only one
# TOTAL NUMBER OF ORDERS
print(f"Total orders: {cursor.fetchone()[0]}")

# being mindful of the call sequence pattern with prove beneficial over time.
# TOTAL UNITS SOLD
cursor.execute("""
SELECT
SUM(quantity)
FROM orders
""")
print(f"Total Units Sold: {cursor.fetchone()[0]}")

# AVERAGE ORDER QUANTITY
# what exactly is happening here? Is this the use of 2 aggregate functions?
# why do we specify the number in the 2nd argument passed?
cursor.execute("""
SELECT
ROUND(AVG(quantity), 1)
FROM orders
""")
# when looking at the avg we specify the quantity like we would have normally.
# we use round as we would with the values. I believe that secondary placement
# is the decimal places.(It is in definite to change placeholders)
print(f"Average Order Quantity: {cursor.fetchone()[0]}")
# before we close we can now make some of the new queries to be able to see
# the specific data we want. Using the aggregate functions where constraints
# and also the join to put table on each other with specific conditions.
# PRICE RANGE OF PRODUCTS
cursor.execute("""
SELECT
MIN(price), MAX(price)
FROM products
""")

# we assign the fetchone to the var row to be able to just print the row index
row = cursor.fetchone()
print(f"Price range: ${row[0]:.2f} - ${row[1]:.2f}")

# GROUP BY SALES PER CATEGORY
cursor.execute("""
SELECT p.category,
               COUNT(o.id) as order_count,
               SUM(o.quantity) as units_sold,
               ROUND(SUM(o.quantity * p.price), 2) as revenue
FROM orders o
INNER JOIN products p ON o.product_id = p.id
GROUP BY p.category
ORDER BY revenue DESC
""")
# Is the foreign key realationship what lets us be able to check when
# orders.product_id = p.id? To me I'd wager no. I say this because 2 we are
# putting the products table on top of the orders and checking weather or not
# the condition will exist will determine the out put. Take note that the null
# values here are left out because we are only looking inner not at what is
# left with the left join.

# since we want to round a very particular thing which is the sum that is why
# we use hte nested aggrigate function

# side note we are grouping by the p.category so all related catagories are
# grouped to their perspective data.

# order by is just letting us display it in the very particular way we want it
for row in cursor.fetchall():
    print(f" {row[0]}: {row[1]} orders, {row[2]} units, ${row[3]:,.2f} revenue")

# HAVING FILTER GROUPS
print("\n=== Popular Products (ordered 2+ times) ===")
cursor.execute("""
SELECT p.name, COUNT(o.id) as times_ordered,
               SUM(o.quantity) as total_units
            FROM orders o
            INNER JOIN products p ON o.product_id = p.id
            GROUP BY p.id, p.name
                    HAVING COUNT(o.id) >= 2
                    ORDER BY times_ordered DESC
""")
# when looking at and thinking about the having here it is critical to
# rememver and realize that this is performed due to the group by and the
# aggregate function count. Where is used in the instances where we want
# to work with individual rows prior to grouping. Here however we groupby
# then look to see where the order id appears more than 2 times. This is like
# a frequency check that applies to the specific group. Where as to find the
# total number of orders we can use all rows with a where clause condition
# to display only over x num.
for row in cursor.fetchall():
    print(f" {row[0]}: ordered {row[1]} times ({row[2]} total units)")


# PRODUCTS THAT COST MORE THAN AVERAGE
print("\n=== Above-Average Price Products ===")
cursor.execute("""
SELECT name, price
               FROM products
               WHERE price > (SELECT AVG(price) FROM products)
               ORDER BY price DESC
""")

for row in cursor.fetchall():
    print(f"  {row[0]}: ${row[1]:.2f}")

# average price for reference
cursor.execute("SELECT ROUND(AVG(price), 2) FROM products")
avg = cursor.fetchone()[0]
print(f"  (Average price: ${avg})")


# SUBQUERY WITH IN (products that have never been ordered)
# products with no orders
print("\n=== Products Never Ordered ===")
cursor.execute("""
SELECT name, category, price
               FROM products
               WHERE id NOT IN (SELECT DISTINCT product_id FROM orders)
""")
results = cursor.fetchall()
if results:
    for row in results:
        print(f"Name:{row[0]} Category:{row[1]} Price:{row[2]:.2f}")
else:
    print("Every product has been ordered before.")

connection.close()
