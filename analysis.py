"""
analysis.py
SQL-powered KPI analysis — demonstrates SQL skills mentioned in resume.
Runs analytical queries directly against the SQLite database.
"""

import sqlite3
import pandas as pd

conn = sqlite3.connect("data/sales_data.db")

print("=" * 65)
print("  SQL-POWERED SALES ANALYSIS")
print("=" * 65)

queries = {
    "1. Monthly Revenue & Target (all BUs)": """
        SELECT month, month_num,
               ROUND(SUM(revenue)/1e6, 2)  AS revenue_M,
               ROUND(SUM(target)/1e6,  2)  AS target_M,
               ROUND(SUM(revenue)/SUM(target)*100, 1) AS achievement_pct
        FROM   sales_transactions
        GROUP  BY month, month_num
        ORDER  BY month_num
    """,

    "2. Business Unit Ranking by Revenue": """
        SELECT business_unit,
               ROUND(SUM(revenue)/1e6, 2) AS total_revenue_M,
               COUNT(*)                   AS total_deals,
               ROUND(AVG(revenue), 0)     AS avg_deal_size,
               ROUND(SUM(revenue)/SUM(target)*100, 1) AS achievement_pct,
               RANK() OVER (ORDER BY SUM(revenue) DESC) AS rank
        FROM   sales_transactions
        GROUP  BY business_unit
        ORDER  BY rank
    """,

    "3. Top 5 Products by Revenue": """
        SELECT product,
               ROUND(SUM(revenue)/1e6, 2) AS revenue_M,
               COUNT(*)                   AS deals,
               ROUND(AVG(revenue), 0)     AS avg_revenue
        FROM   sales_transactions
        GROUP  BY product
        ORDER  BY revenue_M DESC
        LIMIT  5
    """,

    "4. QoQ Revenue Growth": """
        SELECT
            CASE
                WHEN month_num BETWEEN 1 AND 3  THEN 'Q1'
                WHEN month_num BETWEEN 4 AND 6  THEN 'Q2'
                WHEN month_num BETWEEN 7 AND 9  THEN 'Q3'
                ELSE 'Q4'
            END AS quarter,
            ROUND(SUM(revenue)/1e6, 2) AS revenue_M,
            COUNT(*)                   AS deals
        FROM   sales_transactions
        GROUP  BY quarter
        ORDER  BY MIN(month_num)
    """,

    "5. Months Where Achievement < 95% (At-Risk Periods)": """
        SELECT month, month_num,
               ROUND(SUM(revenue)/1e6, 2)  AS revenue_M,
               ROUND(SUM(target)/1e6,  2)  AS target_M,
               ROUND(SUM(revenue)/SUM(target)*100, 1) AS achievement_pct,
               ROUND((SUM(target)-SUM(revenue))/1e6, 2) AS gap_M
        FROM   sales_transactions
        GROUP  BY month, month_num
        HAVING achievement_pct < 95
        ORDER  BY achievement_pct
    """,

    "6. BU × Quarter Crosstab (Revenue ₹M)": """
        SELECT business_unit,
               ROUND(SUM(CASE WHEN month_num BETWEEN 1 AND 3  THEN revenue ELSE 0 END)/1e6,2) AS Q1,
               ROUND(SUM(CASE WHEN month_num BETWEEN 4 AND 6  THEN revenue ELSE 0 END)/1e6,2) AS Q2,
               ROUND(SUM(CASE WHEN month_num BETWEEN 7 AND 9  THEN revenue ELSE 0 END)/1e6,2) AS Q3,
               ROUND(SUM(CASE WHEN month_num BETWEEN 10 AND 12 THEN revenue ELSE 0 END)/1e6,2) AS Q4,
               ROUND(SUM(revenue)/1e6, 2) AS TOTAL
        FROM   sales_transactions
        GROUP  BY business_unit
        ORDER  BY TOTAL DESC
    """,
}

for title, sql in queries.items():
    print(f"\n{'─'*65}")
    print(f"  {title}")
    print(f"{'─'*65}")
    df = pd.read_sql(sql, conn)
    print(df.to_string(index=False))

conn.close()
print("\n" + "="*65)
print("  Analysis complete ✅")
print("="*65)
