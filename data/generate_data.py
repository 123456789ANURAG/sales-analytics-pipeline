"""
generate_data.py
Generates realistic synthetic sales data for the pipeline demo.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import os

random.seed(42)
np.random.seed(42)

# ── Config ────────────────────────────────────────────────────────────────────
N_CUSTOMERS   = 500
N_PRODUCTS    = 80
N_ORDERS      = 5000
START_DATE    = datetime(2023, 1, 1)
END_DATE      = datetime(2025, 3, 31)
OUTPUT_DIR    = os.path.join(os.path.dirname(__file__), "raw")

# ── Reference data ────────────────────────────────────────────────────────────
REGIONS     = ["North", "South", "East", "West", "Central"]
SEGMENTS    = ["Consumer", "Corporate", "Home Office"]
CATEGORIES  = {
    "Technology":   ["Laptop", "Monitor", "Keyboard", "Mouse", "Printer", "Tablet", "Webcam"],
    "Furniture":    ["Chair", "Desk", "Bookcase", "Cabinet", "Sofa", "Table", "Shelf"],
    "Office Supplies": ["Binder", "Paper", "Pen Set", "Stapler", "Labels", "Folder", "Tape"],
}
SHIP_MODES  = ["Standard Class", "Second Class", "First Class", "Same Day"]
CITIES = [
    "Mumbai", "Delhi", "Bangalore", "Hyderabad", "Chennai",
    "Kolkata", "Pune", "Ahmedabad", "Jaipur", "Lucknow",
    "Surat", "Kanpur", "Nagpur", "Indore", "Patna",
]


def random_date(start, end):
    delta = end - start
    return start + timedelta(days=random.randint(0, delta.days))


def generate_customers():
    rows = []
    for i in range(1, N_CUSTOMERS + 1):
        rows.append({
            "customer_id":   f"CUST-{i:04d}",
            "customer_name": f"Customer {i}",
            "segment":       random.choice(SEGMENTS),
            "city":          random.choice(CITIES),
            "region":        random.choice(REGIONS),
        })
    return pd.DataFrame(rows)


def generate_products():
    rows = []
    pid = 1
    for cat, items in CATEGORIES.items():
        for item in items:
            for variant in range(1, 3):          # 2 variants per product
                base_cost  = round(random.uniform(20, 800), 2)
                rows.append({
                    "product_id":   f"PROD-{pid:03d}",
                    "product_name": f"{item} v{variant}",
                    "category":     cat,
                    "sub_category": item,
                    "unit_cost":    base_cost,
                    "list_price":   round(base_cost * random.uniform(1.3, 2.2), 2),
                })
                pid += 1
    return pd.DataFrame(rows)


def generate_orders(customers_df, products_df):
    order_rows, item_rows = [], []
    order_id = 1

    for _ in range(N_ORDERS):
        cust  = customers_df.sample(1).iloc[0]
        odate = random_date(START_DATE, END_DATE)
        sdate = odate + timedelta(days=random.randint(1, 7))

        oid = f"ORD-{order_id:05d}"
        order_rows.append({
            "order_id":     oid,
            "order_date":   odate.date(),
            "ship_date":    sdate.date(),
            "ship_mode":    random.choice(SHIP_MODES),
            "customer_id":  cust["customer_id"],
            "region":       cust["region"],
        })

        # 1‑5 line items per order
        n_items = random.randint(1, 5)
        prods = products_df.sample(n_items)
        for _, prod in prods.iterrows():
            qty      = random.randint(1, 10)
            discount = round(random.choice([0, 0, 0, 0.1, 0.15, 0.2, 0.3]), 2)
            revenue  = round(prod["list_price"] * qty * (1 - discount), 2)
            profit   = round(revenue - prod["unit_cost"] * qty, 2)

            # Inject ~3 % dirty rows for validation demo
            if random.random() < 0.03:
                qty = -qty          # negative quantity (bad data)

            item_rows.append({
                "order_id":   oid,
                "product_id": prod["product_id"],
                "quantity":   qty,
                "discount":   discount,
                "revenue":    revenue,
                "profit":     profit,
            })

        order_id += 1

    return pd.DataFrame(order_rows), pd.DataFrame(item_rows)


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    print("Generating customers …")
    customers = generate_customers()
    customers.to_csv(f"{OUTPUT_DIR}/customers.csv", index=False)

    print("Generating products …")
    products = generate_products()
    products.to_csv(f"{OUTPUT_DIR}/products.csv", index=False)

    print("Generating orders …")
    orders, order_items = generate_orders(customers, products)
    orders.to_csv(f"{OUTPUT_DIR}/orders.csv", index=False)
    order_items.to_csv(f"{OUTPUT_DIR}/order_items.csv", index=False)

    print(f"\n✅  Raw data written to {OUTPUT_DIR}/")
    print(f"    customers  : {len(customers):,} rows")
    print(f"    products   : {len(products):,} rows")
    print(f"    orders     : {len(orders):,} rows")
    print(f"    order_items: {len(order_items):,} rows")


if __name__ == "__main__":
    main()
