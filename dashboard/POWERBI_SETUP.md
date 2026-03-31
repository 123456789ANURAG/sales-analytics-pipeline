# Power BI Setup Guide

This document explains how to connect the pipeline output to Power BI Desktop.

## Data Source

After running the ETL pipeline, two output formats are available:

| Format | Path | Use for |
|--------|------|---------|
| SQLite DB | `data/sales.db` | Power BI via ODBC |
| CSV files | `data/processed/*.csv` | Direct Power BI import |

## Connecting Power BI to SQLite

1. Install the SQLite ODBC driver: https://www.ch-werner.de/sqliteodbc/
2. Open Power BI Desktop → **Get Data** → **ODBC**
3. Select the SQLite DSN pointing to `data/sales.db`
4. Load tables: `fact_sales`, `dim_customers`, `dim_products`

## Connecting via CSV (easier)

1. Power BI Desktop → **Get Data** → **Text/CSV**
2. Load `data/processed/fact_sales.csv`
3. Power Query will auto-detect columns and types

## Recommended Visuals

| Visual | Fields |
|--------|--------|
| KPI Card | `SUM(revenue)`, `SUM(profit)`, `COUNT(order_id)` |
| Line Chart | `period` (x-axis) vs `SUM(revenue)` |
| Bar Chart | `region` vs `SUM(revenue)` |
| Donut Chart | `segment` vs `SUM(revenue)` |
| Matrix Table | `category`, `sub_category` vs revenue + margin |
| Slicer | `order_year`, `region`, `segment` |

## Auto-Refresh Setup

1. Publish the .pbix to **Power BI Service**
2. Go to Dataset Settings → **Scheduled Refresh**
3. Set frequency to **Daily**
4. The `scheduler.py` script updates `sales.db` at 06:00 AM — set Power BI refresh to 06:30 AM

## Alternative: Streamlit Dashboard

If Power BI is not available, the included Streamlit dashboard replicates the same KPIs:

```bash
streamlit run dashboard/dashboard.py
```
