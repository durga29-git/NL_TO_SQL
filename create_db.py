import sqlite3

conn = sqlite3.connect("sales.db")

cursor = conn.cursor()

cursor.execute("""
CREATE TABLE sales(
    order_id INTEGER,
    customer_name TEXT,
    region TEXT,
    product TEXT,
    amount REAL,
    order_date DATE
)
""")

sample_data = [
(1,'John','North','Laptop',50000,'2025-01-01'),
(2,'Mary','South','Mouse',500,'2025-01-03'),
(3,'David','East','Laptop',60000,'2025-01-04'),
(4,'James','West','Keyboard',1200,'2025-01-05'),
(5,'Priya','North','Monitor',15000,'2025-01-07'),
(6,'Kumar','South','Laptop',55000,'2025-01-10')
]

cursor.executemany(
    "INSERT INTO sales VALUES (?,?,?,?,?,?)",
    sample_data
)

conn.commit()
conn.close()

print("Database Created")
