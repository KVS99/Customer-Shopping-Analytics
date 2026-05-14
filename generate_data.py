"""
generate_data.py
Generates realistic synthetic e-commerce data for the Customer Shopping Analytics project.
Run this first before any analysis scripts.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import os

np.random.seed(42)
random.seed(42)

# ── CONFIG ──────────────────────────────────────────────────────────────────
N_CUSTOMERS   = 1_000
N_ORDERS      = 8_500
START_DATE    = datetime(2023, 1, 1)
END_DATE      = datetime(2024, 12, 31)
OUTPUT_DIR    = os.path.join(os.path.dirname(__file__), "..", "data")

CATEGORIES = {
    "Electronics":   {"weight": 0.18, "price_range": (50,  1500)},
    "Clothing":      {"weight": 0.22, "price_range": (15,  250)},
    "Home & Garden": {"weight": 0.15, "price_range": (20,  500)},
    "Sports":        {"weight": 0.12, "price_range": (25,  400)},
    "Books":         {"weight": 0.10, "price_range": (10,  60)},
    "Beauty":        {"weight": 0.09, "price_range": (12,  180)},
    "Toys":          {"weight": 0.08, "price_range": (10,  150)},
    "Grocery":       {"weight": 0.06, "price_range": (5,   80)},
}

PRODUCTS = {
    "Electronics":   ["Wireless Earbuds","Smart Watch","Laptop Stand","USB-C Hub","Bluetooth Speaker",
                      "Mechanical Keyboard","Webcam HD","Power Bank","LED Monitor","Gaming Mouse"],
    "Clothing":      ["Running Shoes","Denim Jacket","Cotton T-Shirt","Yoga Pants","Casual Hoodie",
                      "Formal Shirt","Winter Coat","Sneakers","Polo Shirt","Sport Shorts"],
    "Home & Garden": ["Air Purifier","Coffee Maker","Plant Pot","Throw Blanket","Scented Candle",
                      "Wall Clock","Storage Basket","Desk Lamp","Kitchen Scale","Garden Hose"],
    "Sports":        ["Yoga Mat","Resistance Bands","Dumbbells","Cycling Helmet","Jump Rope",
                      "Foam Roller","Tennis Racket","Swim Goggles","Running Belt","Fitness Tracker"],
    "Books":         ["Python Crash Course","Atomic Habits","The Lean Startup","Deep Work",
                      "Data Science Handbook","Clean Code","System Design Interview","Thinking Fast and Slow"],
    "Beauty":        ["Face Serum","Moisturizer SPF50","Hair Mask","Lip Balm Set","Eye Cream",
                      "Body Scrub","Perfume","Nail Kit","Vitamin C Toner","BB Cream"],
    "Toys":          ["LEGO Set","Remote Control Car","Board Game","Puzzle 1000pc","Action Figure",
                      "Art Supply Kit","Science Kit","Stuffed Animal","Card Game","Bike Helmet Kids"],
    "Grocery":       ["Organic Coffee","Protein Bar Box","Green Tea Pack","Olive Oil","Nut Mix",
                      "Dark Chocolate","Quinoa Bag","Honey Jar","Trail Mix","Oat Milk 6-Pack"],
}

SEGMENTS     = ["Champions", "Loyal Customers", "Potential Loyalists",
                "At Risk", "New Customers", "Lost Customers"]
SEG_WEIGHTS  = [0.15, 0.20, 0.25, 0.15, 0.15, 0.10]

CITIES = ["New York","Los Angeles","Chicago","Houston","Phoenix",
          "Philadelphia","San Antonio","San Diego","Dallas","San Jose",
          "Austin","Jacksonville","Fort Worth","Columbus","Charlotte"]

# ── CUSTOMERS ───────────────────────────────────────────────────────────────
def generate_customers():
    customers = []
    for i in range(1, N_CUSTOMERS + 1):
        reg_date = START_DATE + timedelta(days=random.randint(0, 730))
        customers.append({
            "customer_id":    f"C{i:05d}",
            "first_name":     random.choice(["Alex","Jordan","Taylor","Morgan","Casey",
                                              "Riley","Drew","Quinn","Avery","Logan"]),
            "last_name":      random.choice(["Smith","Johnson","Williams","Brown","Jones",
                                              "Garcia","Miller","Davis","Wilson","Anderson"]),
            "email":          f"customer{i}@example.com",
            "age":            random.randint(18, 72),
            "gender":         random.choice(["M","F","Other"]),
            "city":           random.choice(CITIES),
            "registration_date": reg_date.strftime("%Y-%m-%d"),
            "segment":        np.random.choice(SEGMENTS, p=SEG_WEIGHTS),
        })
    return pd.DataFrame(customers)

# ── PRODUCTS ─────────────────────────────────────────────────────────────────
def generate_products():
    rows = []
    pid  = 1
    for cat, info in CATEGORIES.items():
        lo, hi = info["price_range"]
        for name in PRODUCTS[cat]:
            cost  = round(random.uniform(lo * 0.4, hi * 0.6), 2)
            price = round(cost * random.uniform(1.4, 2.5), 2)
            rows.append({
                "product_id":   f"P{pid:04d}",
                "product_name": name,
                "category":     cat,
                "cost_price":   cost,
                "sale_price":   price,
                "stock":        random.randint(10, 500),
            })
            pid += 1
    return pd.DataFrame(rows)

# ── ORDERS ───────────────────────────────────────────────────────────────────
def generate_orders(customers_df, products_df):
    orders, order_items = [], []
    cat_names    = list(CATEGORIES.keys())
    cat_weights  = [CATEGORIES[c]["weight"] for c in cat_names]

    for oid in range(1, N_ORDERS + 1):
        cust      = customers_df.sample(1).iloc[0]
        reg_dt    = datetime.strptime(cust["registration_date"], "%Y-%m-%d")
        order_dt  = reg_dt + timedelta(days=random.randint(0, (END_DATE - reg_dt).days))

        # seasonal uplift (Q4 boost)
        if order_dt.month in [11, 12]:
            n_items = random.randint(2, 6)
        else:
            n_items = random.randint(1, 4)

        status  = np.random.choice(["Completed","Returned","Pending"], p=[0.85, 0.10, 0.05])
        channel = np.random.choice(["Website","Mobile App","In-Store"], p=[0.55, 0.30, 0.15])

        items_total = 0.0
        for _ in range(n_items):
            cat     = np.random.choice(cat_names, p=cat_weights)
            prod    = products_df[products_df["category"] == cat].sample(1).iloc[0]
            qty     = random.randint(1, 4)
            disc    = round(random.uniform(0, 0.25), 2)
            unit_p  = round(prod["sale_price"] * (1 - disc), 2)
            line_t  = round(unit_p * qty, 2)
            items_total += line_t
            order_items.append({
                "order_item_id": f"OI{len(order_items)+1:07d}",
                "order_id":      f"O{oid:06d}",
                "product_id":    prod["product_id"],
                "product_name":  prod["product_name"],
                "category":      cat,
                "quantity":      qty,
                "unit_price":    unit_p,
                "discount_pct":  disc,
                "line_total":    line_t,
            })

        shipping = round(random.uniform(0, 15), 2) if items_total < 50 else 0.0
        orders.append({
            "order_id":        f"O{oid:06d}",
            "customer_id":     cust["customer_id"],
            "order_date":      order_dt.strftime("%Y-%m-%d"),
            "order_month":     order_dt.strftime("%Y-%m"),
            "order_year":      order_dt.year,
            "quarter":         f"Q{(order_dt.month - 1) // 3 + 1}",
            "status":          status,
            "channel":         channel,
            "subtotal":        round(items_total, 2),
            "shipping_cost":   shipping,
            "total_amount":    round(items_total + shipping, 2),
            "city":            cust["city"],
        })

    return pd.DataFrame(orders), pd.DataFrame(order_items)

# ── MAIN ─────────────────────────────────────────────────────────────────────
def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    print("Generating customers...")
    customers = generate_customers()

    print("Generating products...")
    products  = generate_products()

    print("Generating orders & order items...")
    orders, order_items = generate_orders(customers, products)

    # Save CSVs
    customers.to_csv(  f"{OUTPUT_DIR}/customers.csv",    index=False)
    products.to_csv(   f"{OUTPUT_DIR}/products.csv",     index=False)
    orders.to_csv(     f"{OUTPUT_DIR}/orders.csv",       index=False)
    order_items.to_csv(f"{OUTPUT_DIR}/order_items.csv",  index=False)

    # Save combined Excel workbook
    with pd.ExcelWriter(f"{OUTPUT_DIR}/shopping_analytics.xlsx", engine="openpyxl") as w:
        customers.to_excel(  w, sheet_name="Customers",   index=False)
        products.to_excel(   w, sheet_name="Products",    index=False)
        orders.to_excel(     w, sheet_name="Orders",      index=False)
        order_items.to_excel(w, sheet_name="Order_Items", index=False)

    print(f"\n✅ Data saved to {OUTPUT_DIR}/")
    print(f"   customers:   {len(customers):,} rows")
    print(f"   products:    {len(products):,} rows")
    print(f"   orders:      {len(orders):,} rows")
    print(f"   order_items: {len(order_items):,} rows")

if __name__ == "__main__":
    main()
