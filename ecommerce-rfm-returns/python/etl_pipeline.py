import pandas as pd
import numpy as np
import mysql.connector
from datetime import datetime, timedelta
import random

# 1. Database Connection
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="mySql password",
    database="ecommerce_analytics"
)
cursor = conn.cursor()

# 2. Generate or Load & Clean Retail Dataset
# Note: If using Kaggle's 'online_retail.csv', replace this block with pd.read_csv()
# and apply: df.dropna(subset=['CustomerID'], inplace=True)
np.random.seed(42)
random.seed(42)

cities = ['Hyderabad', 'Bengaluru', 'Mumbai', 'Delhi', 'Chennai', 'Pune']
categories = ['Apparel', 'Footwear', 'Electronics', 'Home Decor', 'Accessories']
return_reasons = ['Size Issue', 'Damaged Item', 'Defective Product', 'Wrong Item Sent']

# Create 1,000 Customers
customers_data = [
    (i, f"Customer_{i}", random.choice(cities), (datetime(2024, 1, 1) + timedelta(days=random.randint(0, 300))).strftime('%Y-%m-%d'))
    for i in range(1001, 2001)
]
cursor.executemany("INSERT IGNORE INTO customers VALUES (%s, %s, %s, %s)", customers_data)

# Create 100 Products
products_data = [
    (f"SKU_{i:03d}", f"Product_{i}", random.choice(categories), round(random.uniform(250, 4500), 2))
    for i in range(1, 101)
]
cursor.executemany("INSERT IGNORE INTO products VALUES (%s, %s, %s, %s)", products_data)

# Create 15,000 Orders
orders_data = []
base_date = datetime(2025, 1, 1)
for oid in range(10001, 25001):
    cid = random.randint(1001, 2000)
    odate = (base_date + timedelta(days=random.randint(0, 360), hours=random.randint(0, 23))).strftime('%Y-%m-%d %H:%M:%S')
    orders_data.append((oid, cid, odate, 'Completed'))

cursor.executemany("INSERT IGNORE INTO orders VALUES (%s, %s, %s, %s)", orders_data)

# Create ~30,000 Order Items (Force specific SKUs to have high return rates)
product_price_map = {p[0]: p[3] for p in products_data}
high_return_skus = {'SKU_005', 'SKU_012', 'SKU_027', 'SKU_044', 'SKU_089'}

order_items_data = []
for oid in range(10001, 25001):
    for _ in range(random.randint(1, 3)):
        sku = f"SKU_{random.randint(1, 100):03d}"
        qty = random.randint(1, 4)
        total = round(qty * product_price_map[sku], 2)
        order_items_data.append((oid, sku, qty, total))

cursor.executemany(
    "INSERT INTO order_items (order_id, product_id, quantity, line_total) VALUES (%s, %s, %s, %s)",
    order_items_data
)
conn.commit()

# Fetch inserted order_items to generate realistic returns
cursor.execute("SELECT oi.order_item_id, oi.product_id, oi.line_total, o.order_date FROM order_items oi JOIN orders o ON oi.order_id = o.order_id")
inserted_items = cursor.fetchall()

returns_data = []
for item_id, sku, line_total, odate in inserted_items:
    return_prob = 0.24 if sku in high_return_skus else 0.06
    if random.random() < return_prob:
        rdate = (odate + timedelta(days=random.randint(2, 14))).strftime('%Y-%m-%d %H:%M:%S')
        reason = 'Size Issue' if sku in {'SKU_005', 'SKU_012'} else random.choice(return_reasons)
        returns_data.append((item_id, rdate, reason, line_total))

cursor.executemany(
    "INSERT INTO returns (order_item_id, return_date, return_reason, refund_amount) VALUES (%s, %s, %s, %s)",
    returns_data
)

conn.commit()
print(f"ETL Complete: Inserted {len(orders_data)} orders, {len(order_items_data)} items, and {len(returns_data)} returns.")
cursor.close()
conn.close()
