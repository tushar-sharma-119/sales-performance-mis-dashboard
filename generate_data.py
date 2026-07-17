"""
generate_data.py
Generates realistic synthetic sales data and saves to SQLite + Excel.
Run this first before anything else.
"""

import sqlite3
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import os

random.seed(42)
np.random.seed(42)

# ── Config ──────────────────────────────────────────────────────────────────
BUSINESS_UNITS = ["North", "South", "East", "West", "Central"]
PRODUCTS       = ["Enterprise Suite", "Pro Plan", "Starter Pack", "Add-ons", "Support Contract"]
SALES_REPS     = [
    "Amit Verma", "Priya Singh", "Rahul Mehta",
    "Sneha Kapoor", "Vikram Das", "Neha Joshi",
    "Arjun Nair", "Divya Sharma", "Rohit Gupta", "Anjali Rao"
]
MONTHS = pd.date_range("2024-01-01", "2024-12-31", freq="MS")

# ── Generate raw transactions ────────────────────────────────────────────────
records = []
for month in MONTHS:
    for bu in BUSINESS_UNITS:
        n_deals = random.randint(8, 20)
        for _ in range(n_deals):
            product  = random.choice(PRODUCTS)
            rep      = random.choice(SALES_REPS)
            base     = {"Enterprise Suite": 80000, "Pro Plan": 35000,
                        "Starter Pack": 12000, "Add-ons": 8000,
                        "Support Contract": 20000}[product]
            revenue  = round(base * np.random.uniform(0.7, 1.4), 2)
            target   = round(base * np.random.uniform(0.85, 1.15), 2)
            close_day = random.randint(1, 28)
            date      = month.replace(day=close_day)
            records.append({
                "transaction_id": f"TXN-{len(records)+1:05d}",
                "date"          : date.strftime("%Y-%m-%d"),
                "month"         : month.strftime("%b-%Y"),
                "month_num"     : month.month,
                "year"          : month.year,
                "business_unit" : bu,
                "product"       : product,
                "sales_rep"     : rep,
                "revenue"       : revenue,
                "target"        : target,
                "deals_closed"  : 1,
            })

df = pd.DataFrame(records)

# ── Save to SQLite ───────────────────────────────────────────────────────────
os.makedirs("data", exist_ok=True)
conn = sqlite3.connect("data/sales_data.db")
df.to_sql("sales_transactions", conn, if_exists="replace", index=False)

# Pre-built views
conn.execute("""
CREATE VIEW IF NOT EXISTS v_monthly_summary AS
SELECT
    month, month_num, year, business_unit,
    ROUND(SUM(revenue), 2)     AS total_revenue,
    ROUND(SUM(target),  2)     AS total_target,
    COUNT(*)                   AS deals_closed,
    ROUND(SUM(revenue)/SUM(target)*100, 1) AS achievement_pct
FROM sales_transactions
GROUP BY month, month_num, year, business_unit;
""")
conn.commit()
conn.close()
print("✅  SQLite DB saved → data/sales_data.db")

# ── Save raw Excel ───────────────────────────────────────────────────────────
df.to_excel("data/raw_sales_data.xlsx", index=False)
print("✅  Raw Excel saved → data/raw_sales_data.xlsx")
print(f"    Total records: {len(df)}")
