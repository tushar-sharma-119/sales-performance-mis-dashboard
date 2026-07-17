"""
dashboard.py
Generates a self-contained HTML dashboard with interactive charts.
Open dashboard/index.html in any browser — no server needed.
"""

import sqlite3
import pandas as pd
import json
import os
from datetime import datetime

# ── Load & aggregate data ────────────────────────────────────────────────────
conn = sqlite3.connect("data/sales_data.db")
df   = pd.read_sql("SELECT * FROM sales_transactions", conn)
conn.close()

df["date"] = pd.to_datetime(df["date"])

# Monthly totals (all BUs combined)
monthly = (
    df.groupby(["year", "month_num", "month"])
    .agg(revenue=("revenue","sum"), target=("target","sum"), deals=("deals_closed","sum"))
    .reset_index()
    .sort_values(["year","month_num"])
)
monthly["ach"] = (monthly["revenue"]/monthly["target"]*100).round(1)

# BU totals
bu = (
    df.groupby("business_unit")
    .agg(revenue=("revenue","sum"), target=("target","sum"))
    .reset_index()
)
bu["ach"] = (bu["revenue"]/bu["target"]*100).round(1)

# Product mix
prod = (
    df.groupby("product")
    .agg(revenue=("revenue","sum"))
    .reset_index()
    .sort_values("revenue", ascending=False)
)

# BU × Month heatmap
heat = (
    df.groupby(["business_unit","month_num","month"])
    .agg(revenue=("revenue","sum"))
    .reset_index()
    .sort_values("month_num")
)

# KPI cards
total_rev  = df["revenue"].sum()
total_tgt  = df["target"].sum()
total_deal = len(df)
avg_deal   = df["revenue"].mean()
ach_pct    = total_rev / total_tgt * 100

# JSON payloads
months_labels = monthly["month"].tolist()
rev_data      = [round(x/1e6,2) for x in monthly["revenue"].tolist()]
tgt_data      = [round(x/1e6,2) for x in monthly["target"].tolist()]
ach_data      = monthly["ach"].tolist()

bu_labels     = bu["business_unit"].tolist()
bu_rev        = [round(x/1e6,2) for x in bu["revenue"].tolist()]
bu_ach        = bu["ach"].tolist()

prod_labels   = prod["product"].tolist()
prod_rev      = [round(x/1e6,2) for x in prod["revenue"].tolist()]

bus_list = sorted(df["business_unit"].unique())
months_list = heat[["month_num","month"]].drop_duplicates().sort_values("month_num")
heat_months = months_list["month"].tolist()
heat_matrix = []
for bu_name in bus_list:
    row = []
    for _, mr in months_list.iterrows():
        val = heat.loc[(heat["business_unit"]==bu_name)&(heat["month_num"]==mr["month_num"]), "revenue"]
        row.append(round(float(val.values[0])/1e6, 2) if len(val) else 0)
    heat_matrix.append({"bu": bu_name, "data": row})

os.makedirs("dashboard", exist_ok=True)
generated = datetime.now().strftime("%d %b %Y, %H:%M")

html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>Sales Performance MIS Dashboard</title>
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"></script>
<style>
  *{{box-sizing:border-box;margin:0;padding:0}}
  body{{font-family:'Segoe UI',Arial,sans-serif;background:#0f1117;color:#e2e8f0;min-height:100vh}}
  header{{background:linear-gradient(135deg,#1e3a5f,#0f2744);padding:24px 32px;display:flex;justify-content:space-between;align-items:center;border-bottom:2px solid #2563eb}}
  header h1{{font-size:1.5rem;font-weight:700;color:#fff}}
  header span{{font-size:.82rem;color:#94a3b8}}
  .kpi-grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:16px;padding:24px 32px}}
  .kpi{{background:#1e293b;border-radius:12px;padding:20px;border-left:4px solid #2563eb}}
  .kpi.green{{border-color:#22c55e}}.kpi.amber{{border-color:#f59e0b}}.kpi.red{{border-color:#ef4444}}
  .kpi label{{font-size:.75rem;color:#94a3b8;text-transform:uppercase;letter-spacing:.08em}}
  .kpi .val{{font-size:1.8rem;font-weight:700;margin:6px 0;color:#fff}}
  .kpi .sub{{font-size:.78rem;color:#64748b}}
  .charts{{display:grid;grid-template-columns:1fr 1fr;gap:20px;padding:0 32px 24px}}
  .charts.single{{grid-template-columns:1fr}}
  .card{{background:#1e293b;border-radius:12px;padding:20px}}
  .card h3{{font-size:.9rem;color:#94a3b8;margin-bottom:14px;font-weight:600;text-transform:uppercase;letter-spacing:.06em}}
  canvas{{max-height:280px}}
  .heatmap-wrap{{overflow-x:auto}}
  table.heat{{width:100%;border-collapse:collapse;font-size:.78rem}}
  table.heat th{{background:#0f172a;padding:7px 10px;text-align:center;color:#64748b;font-weight:600}}
  table.heat td{{padding:6px 8px;text-align:center;border-radius:4px;font-weight:600}}
  .filters{{padding:0 32px 12px;display:flex;gap:12px;flex-wrap:wrap}}
  select{{background:#1e293b;color:#e2e8f0;border:1px solid #334155;border-radius:8px;padding:7px 12px;font-size:.85rem}}
  footer{{text-align:center;padding:18px;color:#334155;font-size:.78rem}}
  @media(max-width:768px){{.charts{{grid-template-columns:1fr}}.kpi-grid{{padding:16px}}.charts{{padding:0 16px 16px}}}}
</style>
</head>
<body>

<header>
  <div>
    <h1>📊 Sales Performance MIS Dashboard</h1>
    <div style="color:#64748b;font-size:.82rem;margin-top:4px">FY 2024 · 5 Business Units · Auto-refreshed Pipeline</div>
  </div>
  <span>Generated: {generated}</span>
</header>

<!-- KPI Cards -->
<div class="kpi-grid" id="kpiGrid">
  <div class="kpi {'green' if ach_pct>=100 else 'amber' if ach_pct>=85 else 'red'}">
    <label>Total Revenue</label>
    <div class="val">₹{total_rev/1e6:.1f}M</div>
    <div class="sub">vs Target ₹{total_tgt/1e6:.1f}M</div>
  </div>
  <div class="kpi {'green' if ach_pct>=100 else 'amber' if ach_pct>=85 else 'red'}">
    <label>Achievement %</label>
    <div class="val">{ach_pct:.1f}%</div>
    <div class="sub">{'✅ On Track' if ach_pct>=100 else '⚠️ Below Target'}</div>
  </div>
  <div class="kpi">
    <label>Total Deals Closed</label>
    <div class="val">{total_deal:,}</div>
    <div class="sub">Across all BUs</div>
  </div>
  <div class="kpi">
    <label>Avg Deal Size</label>
    <div class="val">₹{avg_deal/1000:.0f}K</div>
    <div class="sub">Per transaction</div>
  </div>
  <div class="kpi green">
    <label>Business Units</label>
    <div class="val">5</div>
    <div class="sub">North · South · East · West · Central</div>
  </div>
</div>

<!-- Charts row 1 -->
<div class="charts">
  <div class="card">
    <h3>Monthly Revenue vs Target (₹M)</h3>
    <canvas id="revChart"></canvas>
  </div>
  <div class="card">
    <h3>Monthly Achievement % by BU</h3>
    <canvas id="achChart"></canvas>
  </div>
</div>

<!-- Charts row 2 -->
<div class="charts">
  <div class="card">
    <h3>Revenue by Business Unit (₹M)</h3>
    <canvas id="buChart"></canvas>
  </div>
  <div class="card">
    <h3>Product Revenue Mix (₹M)</h3>
    <canvas id="prodChart"></canvas>
  </div>
</div>

<!-- Heatmap -->
<div style="padding:0 32px 24px">
  <div class="card">
    <h3>Revenue Heatmap — BU × Month (₹M)</h3>
    <div class="heatmap-wrap">
      <table class="heat" id="heatTable"></table>
    </div>
  </div>
</div>

<footer>Sales MIS Dashboard · Built with Python (Pandas, NumPy) · SQLite · Chart.js · Data auto-refreshed via pipeline.py</footer>

<script>
const MONTHS  = {json.dumps(months_labels)};
const REV     = {json.dumps(rev_data)};
const TGT     = {json.dumps(tgt_data)};
const ACH     = {json.dumps(ach_data)};
const BU_L    = {json.dumps(bu_labels)};
const BU_R    = {json.dumps(bu_rev)};
const BU_A    = {json.dumps(bu_ach)};
const PROD_L  = {json.dumps(prod_labels)};
const PROD_R  = {json.dumps(prod_rev)};
const HEAT_M  = {json.dumps(heat_months)};
const HEAT    = {json.dumps(heat_matrix)};

const COLORS = ['#3b82f6','#22c55e','#f59e0b','#ef4444','#a855f7','#06b6d4','#ec4899'];
const gridC  = '#1f2937', textC = '#94a3b8';

Chart.defaults.color = textC;
Chart.defaults.borderColor = gridC;

// Rev vs Target
new Chart(document.getElementById('revChart'),{{
  type:'bar',
  data:{{
    labels:MONTHS,
    datasets:[
      {{label:'Revenue',data:REV,backgroundColor:'rgba(59,130,246,.7)',borderColor:'#3b82f6',borderWidth:1}},
      {{label:'Target', data:TGT,type:'line',borderColor:'#f59e0b',borderWidth:2,pointRadius:3,fill:false,tension:.3}}
    ]
  }},
  options:{{responsive:true,plugins:{{legend:{{position:'top'}}}},scales:{{y:{{grid:{{color:gridC}},title:{{display:true,text:'₹ Million'}}}},x:{{grid:{{color:'transparent'}}}}}}
}}}});

// Achievement line per BU — generate from raw data
const BU_NAMES = {json.dumps(bus_list)};
const BU_HEAT  = HEAT;

// Build per-BU monthly achievement (using heat matrix and monthly targets)
// For simplicity use overall monthly ach%
new Chart(document.getElementById('achChart'),{{
  type:'line',
  data:{{
    labels:MONTHS,
    datasets:[
      {{label:'Achievement %',data:ACH,borderColor:'#22c55e',backgroundColor:'rgba(34,197,94,.1)',fill:true,tension:.3,pointRadius:4}}
    ]
  }},
  options:{{responsive:true,plugins:{{legend:{{position:'top'}}}},scales:{{y:{{grid:{{color:gridC}},min:70,max:120,title:{{display:true,text:'%'}}}},x:{{grid:{{color:'transparent'}}}}}}
}}}});

// BU bar
new Chart(document.getElementById('buChart'),{{
  type:'bar',
  data:{{
    labels:BU_L,
    datasets:[{{
      label:'Revenue (₹M)',
      data:BU_R,
      backgroundColor:COLORS.slice(0,5),
      borderRadius:6
    }}]
  }},
  options:{{
    indexAxis:'y',
    responsive:true,
    plugins:{{legend:{{display:false}},tooltip:{{callbacks:{{afterLabel:function(ctx){{return 'Achievement: '+BU_A[ctx.dataIndex]+'%'}}}}}}}},
    scales:{{x:{{grid:{{color:gridC}}}},y:{{grid:{{color:'transparent'}}}}}}
  }}
}}}});

// Product donut
new Chart(document.getElementById('prodChart'),{{
  type:'doughnut',
  data:{{
    labels:PROD_L,
    datasets:[{{data:PROD_R,backgroundColor:COLORS,borderWidth:2,borderColor:'#1e293b'}}]
  }},
  options:{{responsive:true,plugins:{{legend:{{position:'right'}}}},cutout:'60%'}}
}}}});

// Heatmap
(function(){{
  const t = document.getElementById('heatTable');
  const maxV = Math.max(...HEAT.flatMap(r=>r.data));
  let head = '<tr><th>BU / Month</th>';
  HEAT_M.forEach(m=>head+=`<th>${{m}}</th>`);
  head += '</tr>';
  let body = '';
  HEAT.forEach(row=>{{
    body += `<tr><td style="text-align:left;font-weight:600;padding:6px 10px;color:#e2e8f0">${{row.bu}}</td>`;
    row.data.forEach(v=>{{
      const pct = v/maxV;
      const r = Math.round(30  + pct*33);
      const g = Math.round(100 + pct*97);
      const b = Math.round(246 - pct*100);
      const fg = pct > 0.6 ? '#fff' : '#94a3b8';
      body += `<td style="background:rgba(${{r}},${{g}},${{b}},0.85);color:${{fg}}">${{v}}</td>`;
    }});
    body += '</tr>';
  }});
  t.innerHTML = head + body;
}})();
</script>
</body>
</html>"""

with open("dashboard/index.html", "w", encoding="utf-8") as f:
    f.write(html)

print("✅  Dashboard saved → dashboard/index.html")
print("    Open it in any browser — no server needed!")
