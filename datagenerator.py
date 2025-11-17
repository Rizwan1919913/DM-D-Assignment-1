import sqlite3
import random
from faker import Faker

fk = Faker()
conn = sqlite3.connect("MyCoffee.db")
cur = conn.cursor()
# i am using faker to make dummy data like names  also i am using random values like temp, price etc
# create all tables simple schema
cur.execute(
    """
CREATE TABLE IF NOT EXISTS Customers(
    customer_id INTEGER PRIMARY KEY,
    cust_name TEXT,
    gender TEXT CHECK(gender IN ('Male','Female','Other')),
    loyalty_level TEXT,
    birthyr INTEGER CHECK(birthyr BETWEEN 1950 AND 2010)
)
"""
)

cur.execute(
    """
CREATE TABLE IF NOT EXISTS Products(
    product_id TEXT PRIMARY KEY,
    product_cust_name TEXT,
    category TEXT CHECK(category IN ('Drink','Snack','Dessert')),
    item_price REAL CHECK(item_price > 0),
    temperature_served REAL
)
"""
)

cur.execute(
    """
CREATE TABLE IF NOT EXISTS Orders(
    order_id INTEGER,
    product_id TEXT,
    customer_id INTEGER,
    quantity INTEGER,
    order_date TEXT,
    satisfaction_rating INTEGER,
    total_amount REAL,
    PRIMARY KEY (order_id, product_id),
    FOREIGN KEY (customer_id) REFERENCES Customers(customer_id),
    FOREIGN KEY (product_id) REFERENCES Products(product_id)
)
"""
)


conn.commit()
gen_list = ["Male", "Female", "Other"]
tier_list = ["Bronze", "Silver", "Gold", "Platinum"]

for i in range(150):
    cust_name = fk.name()
    gender = random.choice(gen_list)

    # 5% missing loyalty values
    if random.random() < 0.05:
        loyat = None
    else:
        loyat = random.choice(tier_list)

    DOB = random.randint(1955, 2005)

    cur.execute(
        "INSERT INTO Customers(cust_name, gender, loyalty_level, birthyr) VALUES(?,?,?,?)",
        (cust_name, gender, loyat, DOB),
    )

conn.commit()
# product list
# also with small temperature missing
pro_list = [
    ("DRK001", "Espresso", "Drink", 2.5, 70),
    ("DRK002", "Cappuccino", "Drink", 3.2, 65),
    ("DRK003", "Latte", "Drink", 3.5, 60),
    ("DRK004", "Mocha", "Drink", 3.8, 60),
    ("DRK005", "Americano", "Drink", 2.8, 70),
    ("DRK006", "Hot Chocolate", "Drink", 3.0, 75),
    ("DRK007", "Tea", "Drink", 2.0, 80),
    ("DRK008", "Iced Coffee", "Drink", 3.0, 5),
    ("SNK001", "Cookie", "Snack", 1.5, 25),
    ("SNK002", "Croissant", "Snack", 2.0, 30),
    ("SNK003", "Muffin", "Snack", 2.5, 25),
    ("SNK004", "Donut", "Snack", 1.8, 28),
    ("DST001", "Brownie", "Dessert", 3.0, 30),
    ("DST002", "Cheesecake", "Dessert", 4.0, 10),
    ("DST003", "Tiramisu", "Dessert", 4.5, 8),
    ("DST004", "Fruit Tart", "Dessert", 4.2, 15),
]

for p in pro_list:
    # missing temperatures values
    temp = None if random.random() < 0.05 else p[4]

    cur.execute(
        "INSERT INTO Products VALUES (?,?,?,?,?)", (p[0], p[1], p[2], p[3], temp)
    )

conn.commit()

# creating 1500 orders data and inserting in orders table
cust_ids = [row[0] for row in cur.execute("SELECT customer_id FROM Customers")]
prod_data = cur.execute("SELECT product_id, item_price FROM Products").fetchall()

for order_num in range(1, 1500):
    cust = random.choice(cust_ids)
    num_items = random.randint(1, 3)
    picked_items = random.sample(prod_data, num_items)
    if random.random() < 0.05:
        order_date = None
    else:
        order_date = str(fk.date_between(start_date="-2y", end_date="today"))
    for prod_id, price in picked_items:
        qty = random.randint(1, 5)
        total = round(qty * price, 2)
        rating = random.choice([None, random.randint(1, 5)])
        cur.execute(
            "INSERT INTO Orders(order_id,product_id,customer_id,quantity,order_date,satisfaction_rating,total_amount) VALUES(?,?,?,?,?,?,?)",
            (order_num, prod_id, cust, qty, order_date, rating, total),
        )

conn.commit()

print("Database created ")

conn.close()
