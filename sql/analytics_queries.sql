-- ============================================================
-- analytics_queries.sql
-- Key analytical queries for the Sales Analytics Pipeline
-- Run against: data/sales.db  (SQLite)
-- ============================================================


-- ────────────────────────────────────────────────────────────
-- 1. Total Revenue, Profit & Orders by Year-Month
-- ────────────────────────────────────────────────────────────
SELECT
    order_year,
    order_month,
    COUNT(DISTINCT order_id)        AS total_orders,
    ROUND(SUM(revenue), 2)          AS total_revenue,
    ROUND(SUM(profit), 2)           AS total_profit,
    ROUND(AVG(profit_margin)*100,2) AS avg_margin_pct
FROM fact_sales
GROUP BY order_year, order_month
ORDER BY order_year, order_month;


-- ────────────────────────────────────────────────────────────
-- 2. Revenue by Region
-- ────────────────────────────────────────────────────────────
SELECT
    region,
    COUNT(DISTINCT order_id)   AS orders,
    ROUND(SUM(revenue), 2)     AS revenue,
    ROUND(SUM(profit), 2)      AS profit
FROM fact_sales
GROUP BY region
ORDER BY revenue DESC;


-- ────────────────────────────────────────────────────────────
-- 3. Top 10 Products by Revenue
-- ────────────────────────────────────────────────────────────
SELECT
    product_name,
    category,
    SUM(quantity)              AS units_sold,
    ROUND(SUM(revenue), 2)     AS total_revenue,
    ROUND(SUM(profit), 2)      AS total_profit
FROM fact_sales
GROUP BY product_id, product_name, category
ORDER BY total_revenue DESC
LIMIT 10;


-- ────────────────────────────────────────────────────────────
-- 4. Customer Segmentation KPIs
-- ────────────────────────────────────────────────────────────
SELECT
    segment,
    COUNT(DISTINCT customer_id) AS unique_customers,
    COUNT(DISTINCT order_id)    AS total_orders,
    ROUND(SUM(revenue), 2)      AS total_revenue,
    ROUND(AVG(revenue), 2)      AS avg_order_value
FROM fact_sales
GROUP BY segment
ORDER BY total_revenue DESC;


-- ────────────────────────────────────────────────────────────
-- 5. Category Performance
-- ────────────────────────────────────────────────────────────
SELECT
    category,
    sub_category,
    ROUND(SUM(revenue), 2)      AS revenue,
    ROUND(SUM(profit), 2)       AS profit,
    ROUND(AVG(discount)*100, 1) AS avg_discount_pct
FROM fact_sales
GROUP BY category, sub_category
ORDER BY category, revenue DESC;


-- ────────────────────────────────────────────────────────────
-- 6. Shipping Mode Efficiency
-- ────────────────────────────────────────────────────────────
SELECT
    ship_mode,
    COUNT(DISTINCT order_id)    AS orders,
    ROUND(AVG(days_to_ship), 1) AS avg_days_to_ship,
    ROUND(SUM(revenue), 2)      AS revenue
FROM fact_sales
GROUP BY ship_mode
ORDER BY avg_days_to_ship;


-- ────────────────────────────────────────────────────────────
-- 7. Monthly Revenue Trend (for Power BI line chart)
-- ────────────────────────────────────────────────────────────
SELECT
    PRINTF('%d-%02d', order_year, order_month) AS period,
    ROUND(SUM(revenue), 2)                     AS revenue,
    ROUND(SUM(profit), 2)                      AS profit
FROM fact_sales
GROUP BY order_year, order_month
ORDER BY order_year, order_month;


-- ────────────────────────────────────────────────────────────
-- 8. Repeat Customers (ordered more than once)
-- ────────────────────────────────────────────────────────────
SELECT
    customer_id,
    customer_name,
    segment,
    region,
    COUNT(DISTINCT order_id)  AS order_count,
    ROUND(SUM(revenue), 2)    AS lifetime_value
FROM fact_sales
GROUP BY customer_id, customer_name, segment, region
HAVING order_count > 1
ORDER BY lifetime_value DESC
LIMIT 20;
