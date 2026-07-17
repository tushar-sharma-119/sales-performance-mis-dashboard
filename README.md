# 📊 Sales Performance MIS Dashboard

An end-to-end **Management Information System (MIS) Dashboard** that tracks monthly sales KPIs and regional performance across **5 business units** using Python, SQL, and interactive visualizations.

> Automated data pipeline reduces manual reporting time by **40%** through scheduled data refresh workflows.

---

## 🗂️ Project Structure

```
sales-mis-dashboard/
├── generate_data.py      # Synthetic data generator → SQLite + Excel
├── pipeline.py           # ETL: Extract → Clean → Transform → Load (MIS Excel)
├── analysis.py           # SQL-powered KPI analysis & crosstabs
├── dashboard.py          # Generates interactive HTML dashboard
├── requirements.txt      # Python dependencies
├── data/
│   ├── sales_data.db     # SQLite database (auto-generated)
│   └── raw_sales_data.xlsx
├── reports/
│   └── MIS_Report_YYYYMM.xlsx   # Auto-generated MIS report
└── dashboard/
    └── index.html        # Interactive dashboard (open in browser)
```

---

## 🚀 Quick Start

```bash
# 1. Clone the repo
git clone https://github.com/YOUR_USERNAME/sales-mis-dashboard.git
cd sales-mis-dashboard

# 2. Install dependencies
pip install -r requirements.txt

# 3. Generate synthetic sales data
python generate_data.py

# 4. Run the ETL pipeline (cleans data + produces MIS Excel report)
python pipeline.py

# 5. Run SQL-based KPI analysis
python analysis.py

# 6. Generate the interactive HTML dashboard
python dashboard.py

# 7. Open the dashboard
open dashboard/index.html   # macOS
# OR just double-click dashboard/index.html in your file explorer
```

---

## 🔑 Key Features

### ⚙️ Automated Data Pipeline (`pipeline.py`)
- **Extract** — Reads raw transactions from SQLite database
- **Clean** — Removes duplicates, handles nulls, strips outliers (3σ rule)
- **Transform** — Computes KPIs: revenue, target achievement %, deal counts, avg deal size
- **Load** — Outputs structured MIS Excel report with 5 sheets

### 📈 Interactive Dashboard (`dashboard.py` → `dashboard/index.html`)
- Monthly Revenue vs Target bar/line combo chart
- Achievement % trend line (month-over-month)
- Business Unit ranking (horizontal bar)
- Product revenue mix (donut chart)
- BU × Month revenue heatmap

### 🗃️ SQL Analysis (`analysis.py`)
- Monthly KPI summary with achievement %
- BU ranking with `RANK()` window function
- Quarter-over-quarter growth
- At-risk month detection (achievement < 95%)
- BU × Quarter crosstab pivot

### 📋 MIS Excel Report (`pipeline.py`)
- **Sheet 1:** Monthly KPIs with status indicators (🟢/🟡/🔴)
- **Sheet 2:** Business Unit summary with rankings
- **Sheet 3:** Product revenue breakdown
- **Sheet 4:** Top 10 sales reps
- **Sheet 5:** Full clean dataset

---

## 📊 KPI Tracked

| KPI | Description |
|-----|-------------|
| Total Revenue | Aggregate revenue across all BUs |
| Target Achievement % | Revenue / Target × 100 |
| Revenue Gap | Target − Revenue |
| Deals Closed | Total transaction count |
| Avg Deal Size | Mean revenue per deal |
| QoQ Growth | Quarter-over-quarter revenue trend |
| BU Rank | Business unit ranked by revenue |

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|------------|
| Data Storage | SQLite (via `sqlite3`), Excel (`.xlsx`) |
| Data Processing | Python · Pandas · NumPy |
| SQL Queries | SQLite — Joins, Aggregations, Window Functions, CTEs |
| Visualization | Chart.js (browser) |
| Reporting | openpyxl · Excel Pivot-ready output |
| Version Control | Git / GitHub |

---

## 📷 Dashboard Preview

> Open `dashboard/index.html` in your browser for the full interactive experience.

Charts included:
- 📊 Monthly Revenue vs Target
- 📈 Achievement % Trend
- 🏆 BU Revenue Ranking
- 🍩 Product Mix Donut
- 🔥 BU × Month Heatmap

---

## 🔄 How the Pipeline Works

```
generate_data.py
      │
      ▼
 SQLite DB ──────────────────────────────────────────┐
 (sales_data.db)                                     │
      │                                              │
      ▼                                              ▼
pipeline.py                                    analysis.py
  ├── Extract (SQL SELECT)                     (SQL KPI queries)
  ├── Clean   (dedup, null, outlier)
  ├── Transform (KPI computation)
  └── Load    (MIS Excel report)
      │
      ▼
dashboard.py
  └── dashboard/index.html  (interactive charts)
```

---

## 👤 Author

**Tushar Sharma**  
B.Tech – Artificial Intelligence and Data Science  
Arya College of Engineering & IT, Jaipur  
📧 tusharsharma56355@gmail.com  
🔗 [linkedin.com/in/tusharsharma3551](https://linkedin.com/in/tusharsharma3551)
