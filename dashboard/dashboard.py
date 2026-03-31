"""
dashboard.py
Streamlit dashboard replicating the Power BI KPIs described in the resume.
Acts as a live demo when Power BI is not available.

Run: streamlit run dashboard/dashboard.py
"""

import sqlite3
import os
import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

# ── Config ─────────────────────────────────────────────────────────────────────
DB_PATH = os.path.join(os.path.dirname(__file__), "../data/sales.db")

st.set_page_config(
    page_title="Sales Analytics Dashboard",
    page_icon="📊",
    layout="wide",
)

# ── Load data ──────────────────────────────────────────────────────────────────
@st.cache_data(ttl=300)
def load(query: str) -> pd.DataFrame:
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df


# ── Header ─────────────────────────────────────────────────────────────────────
st.title("📊 Sales Analytics Dashboard")
st.caption("Automated Sales Analytics Pipeline | Python · SQL · Power BI")

# ── Sidebar filters ────────────────────────────────────────────────────────────
st.sidebar.header("Filters")
years_df = load("SELECT DISTINCT order_year FROM fact_sales ORDER BY order_year")
years    = ["All"] + years_df["order_year"].astype(str).tolist()
sel_year = st.sidebar.selectbox("Year", years)

regions_df = load("SELECT DISTINCT region FROM fact_sales ORDER BY region")
regions    = ["All"] + regions_df["region"].tolist()
sel_region = st.sidebar.selectbox("Region", regions)

where_clauses = []
if sel_year   != "All": where_clauses.append(f"order_year = {sel_year}")
if sel_region != "All": where_clauses.append(f"region = '{sel_region}'")
WHERE = ("WHERE " + " AND ".join(where_clauses)) if where_clauses else ""

# ── KPI cards ──────────────────────────────────────────────────────────────────
kpi = load(f"""
    SELECT
        COUNT(DISTINCT order_id)        AS orders,
        ROUND(SUM(revenue), 0)          AS revenue,
        ROUND(SUM(profit), 0)           AS profit,
        ROUND(AVG(profit_margin)*100,1) AS margin
    FROM fact_sales {WHERE}
""").iloc[0]

c1, c2, c3, c4 = st.columns(4)
c1.metric("🛒 Total Orders",   f"{int(kpi['orders']):,}")
c2.metric("💰 Total Revenue",  f"₹{int(kpi['revenue']):,}")
c3.metric("📈 Total Profit",   f"₹{int(kpi['profit']):,}")
c4.metric("📊 Avg Margin",     f"{kpi['margin']}%")

st.divider()

# ── Row 1: Revenue trend + Region breakdown ────────────────────────────────────
col1, col2 = st.columns([2, 1])

with col1:
    trend = load(f"""
        SELECT PRINTF('%d-%02d', order_year, order_month) AS period,
               ROUND(SUM(revenue),2) AS revenue,
               ROUND(SUM(profit),2)  AS profit
        FROM fact_sales {WHERE}
        GROUP BY order_year, order_month
        ORDER BY order_year, order_month
    """)
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=trend["period"], y=trend["revenue"],
                             name="Revenue", line=dict(color="#2563EB", width=2)))
    fig.add_trace(go.Scatter(x=trend["period"], y=trend["profit"],
                             name="Profit",  line=dict(color="#16A34A", width=2)))
    fig.update_layout(title="Monthly Revenue & Profit Trend",
                      xaxis_title="Month", yaxis_title="₹",
                      legend=dict(x=0.01, y=0.99))
    st.plotly_chart(fig, use_container_width=True)

with col2:
    region_df = load(f"""
        SELECT region, ROUND(SUM(revenue),2) AS revenue
        FROM fact_sales {WHERE}
        GROUP BY region ORDER BY revenue DESC
    """)
    fig2 = px.bar(region_df, x="revenue", y="region", orientation="h",
                  color="revenue", color_continuous_scale="Blues",
                  title="Revenue by Region")
    fig2.update_layout(coloraxis_showscale=False, yaxis_title="")
    st.plotly_chart(fig2, use_container_width=True)

# ── Row 2: Segment donut + Category bar ───────────────────────────────────────
col3, col4 = st.columns(2)

with col3:
    seg = load(f"""
        SELECT segment, ROUND(SUM(revenue),2) AS revenue
        FROM fact_sales {WHERE}
        GROUP BY segment
    """)
    fig3 = px.pie(seg, names="segment", values="revenue",
                  title="Revenue by Customer Segment", hole=0.45)
    st.plotly_chart(fig3, use_container_width=True)

with col4:
    cat = load(f"""
        SELECT category, ROUND(SUM(revenue),2) AS revenue,
               ROUND(SUM(profit),2) AS profit
        FROM fact_sales {WHERE}
        GROUP BY category ORDER BY revenue DESC
    """)
    fig4 = px.bar(cat, x="category", y=["revenue", "profit"],
                  barmode="group", title="Revenue vs Profit by Category",
                  color_discrete_map={"revenue": "#2563EB", "profit": "#16A34A"})
    st.plotly_chart(fig4, use_container_width=True)

# ── Row 3: Top products table ─────────────────────────────────────────────────
st.subheader("🏆 Top 10 Products by Revenue")
top_products = load(f"""
    SELECT product_name, category,
           SUM(quantity) AS units_sold,
           ROUND(SUM(revenue),2) AS total_revenue,
           ROUND(SUM(profit),2)  AS total_profit,
           ROUND(AVG(profit_margin)*100,1) AS margin_pct
    FROM fact_sales {WHERE}
    GROUP BY product_id, product_name, category
    ORDER BY total_revenue DESC LIMIT 10
""")
st.dataframe(top_products, use_container_width=True, hide_index=True)

st.caption("Data refreshes automatically every 5 minutes · Built with Python, SQLite, Streamlit, Plotly")
