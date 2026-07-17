"""
pipeline.py
Automated data cleaning & KPI computation pipeline (Python + Pandas + SQL).
Reads raw sales data → cleans → computes KPIs → outputs MIS Excel report.
"""

import sqlite3
import pandas as pd
import numpy as np
import os
from datetime import datetime

print("=" * 60)
print("  Sales MIS Pipeline  |  ", datetime.now().strftime("%Y-%m-%d %H:%M"))
print("=" * 60)

# ── 1. EXTRACT ───────────────────────────────────────────────────────────────
print("\n[1/4] Extracting data from SQLite...")
conn = sqlite3.connect("data/sales_data.db")
df   = pd.read_sql("SELECT * FROM sales_transactions", conn)
conn.close()
print(f"      Loaded {len(df):,} records.")

# ── 2. CLEAN ─────────────────────────────────────────────────────────────────
print("\n[2/4] Cleaning data...")
before = len(df)

df["date"]    = pd.to_datetime(df["date"])
df["revenue"] = pd.to_numeric(df["revenue"], errors="coerce")
df["target"]  = pd.to_numeric(df["target"],  errors="coerce")

# Drop nulls & duplicates
df.dropna(subset=["revenue", "target", "business_unit"], inplace=True)
df.drop_duplicates(subset="transaction_id", inplace=True)

# Remove outliers (revenue > 3 SD from mean)
mu, sd  = df["revenue"].mean(), df["revenue"].std()
df      = df[df["revenue"].between(mu - 3*sd, mu + 3*sd)]

after = len(df)
print(f"      Removed {before - after} dirty / duplicate rows. Clean rows: {after:,}")

# ── 3. TRANSFORM / KPI COMPUTATION ───────────────────────────────────────────
print("\n[3/4] Computing KPIs...")

# Monthly summary per BU
monthly = (
    df.groupby(["year", "month_num", "month", "business_unit"])
    .agg(
        total_revenue  = ("revenue", "sum"),
        total_target   = ("target",  "sum"),
        deals_closed   = ("deals_closed", "sum"),
        avg_deal_size  = ("revenue", "mean"),
    )
    .reset_index()
    .sort_values(["year", "month_num", "business_unit"])
)
monthly["achievement_pct"] = (monthly["total_revenue"] / monthly["total_target"] * 100).round(1)
monthly["revenue_gap"]     = (monthly["total_target"] - monthly["total_revenue"]).round(2)
monthly["status"]          = monthly["achievement_pct"].apply(
    lambda x: "🟢 On Track" if x >= 100 else ("🟡 At Risk" if x >= 85 else "🔴 Behind")
)

# Overall BU summary
bu_summary = (
    df.groupby("business_unit")
    .agg(
        total_revenue = ("revenue", "sum"),
        total_target  = ("target",  "sum"),
        total_deals   = ("deals_closed", "sum"),
    )
    .reset_index()
)
bu_summary["achievement_pct"] = (bu_summary["total_revenue"] / bu_summary["total_target"] * 100).round(1)
bu_summary["rank"]            = bu_summary["total_revenue"].rank(ascending=False).astype(int)
bu_summary.sort_values("rank", inplace=True)

# Top products
product_summary = (
    df.groupby("product")
    .agg(revenue=("revenue","sum"), deals=("deals_closed","sum"))
    .reset_index()
    .sort_values("revenue", ascending=False)
)

# Top sales reps
rep_summary = (
    df.groupby("sales_rep")
    .agg(revenue=("revenue","sum"), deals=("deals_closed","sum"))
    .reset_index()
    .sort_values("revenue", ascending=False)
    .head(10)
)

print("      KPIs computed ✓")

# ── 4. LOAD — MIS Excel Report ────────────────────────────────────────────────
print("\n[4/4] Writing MIS Excel report...")

os.makedirs("reports", exist_ok=True)
out_path = f"reports/MIS_Report_{datetime.now().strftime('%Y%m')}.xlsx"

with pd.ExcelWriter(out_path, engine="openpyxl") as writer:
    monthly.to_excel(writer, sheet_name="Monthly KPIs",     index=False)
    bu_summary.to_excel(writer, sheet_name="BU Summary",    index=False)
    product_summary.to_excel(writer, sheet_name="Products", index=False)
    rep_summary.to_excel(writer, sheet_name="Top Reps",     index=False)
    df.to_excel(writer, sheet_name="Clean Data",             index=False)

print(f"      Saved → {out_path}")

# ── Console KPI snapshot ──────────────────────────────────────────────────────
print("\n" + "─" * 60)
print("  📊  KPI SNAPSHOT")
print("─" * 60)
total_rev = df["revenue"].sum()
total_tgt = df["target"].sum()
print(f"  Total Revenue  : ₹{total_rev:>14,.0f}")
print(f"  Total Target   : ₹{total_tgt:>14,.0f}")
print(f"  Achievement    : {total_rev/total_tgt*100:>13.1f}%")
print(f"  Total Deals    : {len(df):>14,}")
print(f"  Avg Deal Size  : ₹{df['revenue'].mean():>14,.0f}")
print("\n  Top BU by Revenue:")
for _, row in bu_summary.iterrows():
    print(f"    #{row['rank']}  {row['business_unit']:<10}  ₹{row['total_revenue']:>12,.0f}  ({row['achievement_pct']}%)")
print("─" * 60)
print("  Pipeline complete ✅")
print("─" * 60)
