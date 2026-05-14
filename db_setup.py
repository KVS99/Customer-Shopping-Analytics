"""
db_setup.py
Creates a SQLite database from the CSV files and verifies all queries run.
"""
import sqlite3, pandas as pd, os

BASE     = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE, "data")
DB_PATH  = os.path.join(BASE, "data", "shopping_analytics.db")

def create_db():
    conn = sqlite3.connect(DB_PATH)
    tables = {
        "customers":   "customers.csv",
        "products":    "products.csv",
        "orders":      "orders.csv",
        "order_items": "order_items.csv",
    }
    for tbl, fname in tables.items():
        df = pd.read_csv(f"{DATA_DIR}/{fname}")
        df.to_sql(tbl, conn, if_exists="replace", index=False)
        print(f"  ✔ Loaded {tbl}: {len(df):,} rows")

    # Quick sanity check
    kpi = pd.read_sql("""
        SELECT COUNT(DISTINCT order_id)    AS orders,
               ROUND(SUM(total_amount),2)  AS revenue,
               ROUND(AVG(total_amount),2)  AS aov
        FROM orders WHERE status='Completed'
    """, conn)
    print("\n  KPI Sanity Check:")
    print(kpi.to_string(index=False))
    conn.close()
    print(f"\n✅  SQLite DB saved: {DB_PATH}")

if __name__ == "__main__":
    create_db()
