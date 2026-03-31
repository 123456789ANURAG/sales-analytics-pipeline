# 📊 Automated Sales Analytics Pipeline

> End-to-end ETL pipeline with data validation, SQLite storage, automated daily refresh, and an interactive KPI dashboard.

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python)
![SQL](https://img.shields.io/badge/SQL-SQLite-lightgrey?logo=sqlite)
![Streamlit](https://img.shields.io/badge/Dashboard-Streamlit-red?logo=streamlit)
![Power BI](https://img.shields.io/badge/Power%20BI-Compatible-yellow?logo=powerbi)

---

## 🗂 Project Structure

```
sales-analytics-pipeline/
├── data/
│   ├── generate_data.py        # Synthetic data generator
│   ├── raw/                    # Raw CSV files (generated)
│   └── processed/              # Cleaned/transformed CSVs
├── etl/
│   ├── etl_pipeline.py         # Extract → Validate → Transform → Load
│   └── scheduler.py            # APScheduler daily auto-refresh
├── sql/
│   └── analytics_queries.sql   # KPI queries (revenue, margin, segments)
├── dashboard/
│   ├── dashboard.py            # Streamlit KPI dashboard
│   └── POWERBI_SETUP.md        # Power BI connection guide
├── requirements.txt
└── README.md
```

---

## 🚀 Quick Start

```bash
# 1. Clone and install
git clone https://github.com/YOUR_USERNAME/sales-analytics-pipeline.git
cd sales-analytics-pipeline
pip install -r requirements.txt

# 2. Generate synthetic data
python data/generate_data.py

# 3. Run the ETL pipeline
python etl/etl_pipeline.py

# 4. Launch the dashboard
streamlit run dashboard/dashboard.py
```

---

## ⚙️ What Each Step Does

### 1. Data Generation (`data/generate_data.py`)
Generates realistic synthetic sales data across 4 tables:
- **customers** — 500 customers across 5 regions and 3 segments
- **products** — 80 products across Technology, Furniture, Office Supplies
- **orders** — 5,000 orders with shipping info
- **order_items** — Line items with revenue, profit, discount

Intentionally injects ~3% dirty rows (negative quantities) to demonstrate validation.

### 2. ETL Pipeline (`etl/etl_pipeline.py`)

| Stage | What happens |
|-------|-------------|
| **Extract** | Reads CSVs from `data/raw/` |
| **Validate** | Checks nulls, duplicates, negative quantities, date logic |
| **Transform** | Derives `days_to_ship`, `order_quarter`, `profit_margin`; removes bad rows |
| **Load** | Writes 5 tables to `data/sales.db` (SQLite) + processed CSVs |

### 3. Scheduler (`etl/scheduler.py`)
Runs the pipeline automatically every day at 06:00 AM using APScheduler.

```bash
python etl/scheduler.py   # keeps running in background
```

### 4. Dashboard (`dashboard/dashboard.py`)
Streamlit + Plotly dashboard with:
- KPI cards: Orders, Revenue, Profit, Avg Margin
- Monthly Revenue & Profit trend line chart
- Revenue by Region bar chart
- Customer Segment donut chart
- Category-level bar chart
- Top 10 Products table
- Year / Region sidebar filters

---

## 📈 Power BI

See [`dashboard/POWERBI_SETUP.md`](dashboard/POWERBI_SETUP.md) for connecting Power BI Desktop to the SQLite DB or processed CSVs and setting up scheduled refresh.

---

## 🔍 Sample SQL Queries

```sql
-- Monthly revenue trend
SELECT PRINTF('%d-%02d', order_year, order_month) AS period,
       ROUND(SUM(revenue), 2) AS revenue
FROM fact_sales
GROUP BY order_year, order_month
ORDER BY period;

-- Top segments by revenue
SELECT segment, ROUND(SUM(revenue),2) AS revenue
FROM fact_sales
GROUP BY segment ORDER BY revenue DESC;
```

Full query set: [`sql/analytics_queries.sql`](sql/analytics_queries.sql)

---

## 🛠 Tech Stack

| Tool | Role |
|------|------|
| Python / Pandas | Data generation, transformation |
| SQLite | Lightweight data warehouse |
| APScheduler | Daily pipeline automation |
| Streamlit | Interactive KPI dashboard |
| Plotly | Charts and visualizations |
| Power BI | Enterprise reporting layer |

---

## 📸 Dashboard Preview

Run `streamlit run dashboard/dashboard.py` after the ETL step to see the live dashboard.

---

*Built as part of the Data Analytics Portfolio — Anurag Tripathi, HBTU*
