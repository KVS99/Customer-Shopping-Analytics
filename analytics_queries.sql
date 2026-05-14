-- ============================================================
--  Customer Shopping Analytics — SQL Query Library
--  Compatible with: SQLite, PostgreSQL, MySQL (minor tweaks)
--  Run after loading CSVs via db_setup.py
-- ============================================================


-- ────────────────────────────────────────────────────────────
-- 1. OVERALL KPI DASHBOARD
-- ────────────────────────────────────────────────────────────
SELECT
    COUNT(DISTINCT o.order_id)        AS total_orders,
    COUNT(DISTINCT o.customer_id)     AS unique_customers,
    ROUND(SUM(o.total_amount), 2)     AS total_revenue,
    ROUND(AVG(o.total_amount), 2)     AS avg_order_value,
    ROUND(SUM(oi.quantity) * 1.0
          / COUNT(DISTINCT o.order_id), 2) AS avg_items_per_order,
    ROUND(SUM(o.total_amount)
          / COUNT(DISTINCT o.customer_id), 2) AS revenue_per_customer
FROM orders o
JOIN order_items oi ON o.order_id = oi.order_id
WHERE o.status = 'Completed';


-- ────────────────────────────────────────────────────────────
-- 2. MONTHLY REVENUE TREND
-- ────────────────────────────────────────────────────────────
SELECT
    order_month,
    COUNT(DISTINCT order_id)      AS order_count,
    COUNT(DISTINCT customer_id)   AS customer_count,
    ROUND(SUM(total_amount), 2)   AS revenue,
    ROUND(AVG(total_amount), 2)   AS aov
FROM orders
WHERE status = 'Completed'
GROUP BY order_month
ORDER BY order_month;


-- ────────────────────────────────────────────────────────────
-- 3. REVENUE BY PRODUCT CATEGORY
-- ────────────────────────────────────────────────────────────
SELECT
    oi.category,
    COUNT(DISTINCT o.order_id)        AS order_count,
    SUM(oi.quantity)                  AS units_sold,
    ROUND(SUM(oi.line_total), 2)      AS total_revenue,
    ROUND(AVG(oi.unit_price), 2)      AS avg_unit_price,
    ROUND(SUM(oi.line_total) * 100.0
          / SUM(SUM(oi.line_total)) OVER (), 1) AS revenue_pct
FROM order_items oi
JOIN orders o ON oi.order_id = o.order_id
WHERE o.status = 'Completed'
GROUP BY oi.category
ORDER BY total_revenue DESC;


-- ────────────────────────────────────────────────────────────
-- 4. TOP 10 PRODUCTS BY REVENUE
-- ────────────────────────────────────────────────────────────
SELECT
    oi.product_id,
    oi.product_name,
    oi.category,
    COUNT(DISTINCT o.order_id)   AS times_ordered,
    SUM(oi.quantity)             AS units_sold,
    ROUND(SUM(oi.line_total), 2) AS total_revenue,
    ROUND(AVG(oi.unit_price), 2) AS avg_price
FROM order_items oi
JOIN orders o ON oi.order_id = o.order_id
WHERE o.status = 'Completed'
GROUP BY oi.product_id, oi.product_name, oi.category
ORDER BY total_revenue DESC
LIMIT 10;


-- ────────────────────────────────────────────────────────────
-- 5. CUSTOMER SEGMENT PERFORMANCE
-- ────────────────────────────────────────────────────────────
SELECT
    c.segment,
    COUNT(DISTINCT c.customer_id)   AS customer_count,
    COUNT(DISTINCT o.order_id)      AS total_orders,
    ROUND(SUM(o.total_amount), 2)   AS total_revenue,
    ROUND(AVG(o.total_amount), 2)   AS aov,
    ROUND(COUNT(DISTINCT o.order_id) * 1.0
          / COUNT(DISTINCT c.customer_id), 2) AS orders_per_customer
FROM customers c
LEFT JOIN orders o ON c.customer_id = o.customer_id
    AND o.status = 'Completed'
GROUP BY c.segment
ORDER BY total_revenue DESC;


-- ────────────────────────────────────────────────────────────
-- 6. REPEAT PURCHASE RATE
-- ────────────────────────────────────────────────────────────
WITH order_counts AS (
    SELECT
        customer_id,
        COUNT(DISTINCT order_id) AS num_orders
    FROM orders
    WHERE status = 'Completed'
    GROUP BY customer_id
)
SELECT
    COUNT(*) AS total_customers,
    SUM(CASE WHEN num_orders > 1 THEN 1 ELSE 0 END) AS repeat_customers,
    ROUND(SUM(CASE WHEN num_orders > 1 THEN 1 ELSE 0 END) * 100.0
          / COUNT(*), 2)                             AS repeat_rate_pct,
    ROUND(AVG(num_orders), 2)                        AS avg_orders_per_customer,
    MAX(num_orders)                                  AS max_orders_single_customer
FROM order_counts;


-- ────────────────────────────────────────────────────────────
-- 7. CHANNEL PERFORMANCE
-- ────────────────────────────────────────────────────────────
SELECT
    channel,
    COUNT(DISTINCT order_id)    AS order_count,
    COUNT(DISTINCT customer_id) AS customer_count,
    ROUND(SUM(total_amount), 2) AS revenue,
    ROUND(AVG(total_amount), 2) AS aov,
    ROUND(SUM(total_amount) * 100.0
          / SUM(SUM(total_amount)) OVER (), 1) AS revenue_share_pct
FROM orders
WHERE status = 'Completed'
GROUP BY channel
ORDER BY revenue DESC;


-- ────────────────────────────────────────────────────────────
-- 8. RFM SCORING (SQLite-compatible)
-- ────────────────────────────────────────────────────────────
WITH rfm_base AS (
    SELECT
        customer_id,
        CAST(julianday('now') - julianday(MAX(order_date)) AS INTEGER) AS recency_days,
        COUNT(DISTINCT order_id)   AS frequency,
        ROUND(SUM(total_amount),2) AS monetary
    FROM orders
    WHERE status = 'Completed'
    GROUP BY customer_id
),
rfm_scored AS (
    SELECT *,
        NTILE(5) OVER (ORDER BY recency_days DESC) AS r_score,
        NTILE(5) OVER (ORDER BY frequency ASC)     AS f_score,
        NTILE(5) OVER (ORDER BY monetary ASC)      AS m_score
    FROM rfm_base
)
SELECT
    customer_id,
    recency_days,
    frequency,
    monetary,
    r_score, f_score, m_score,
    (r_score + f_score + m_score) AS rfm_total,
    CASE
        WHEN r_score >= 4 AND f_score >= 4 AND m_score >= 4 THEN 'Champions'
        WHEN r_score >= 3 AND f_score >= 3                   THEN 'Loyal Customers'
        WHEN r_score >= 4 AND f_score <= 2                   THEN 'New Customers'
        WHEN r_score >= 3 AND m_score >= 3                   THEN 'Potential Loyalists'
        WHEN r_score <= 2 AND f_score >= 3                   THEN 'At Risk'
        WHEN r_score <= 1                                    THEN 'Lost'
        ELSE 'Hibernating'
    END AS rfm_segment
FROM rfm_scored
ORDER BY rfm_total DESC;


-- ────────────────────────────────────────────────────────────
-- 9. QUARTERLY SALES COMPARISON
-- ────────────────────────────────────────────────────────────
SELECT
    order_year,
    quarter,
    COUNT(DISTINCT order_id)    AS orders,
    COUNT(DISTINCT customer_id) AS customers,
    ROUND(SUM(total_amount), 2) AS revenue,
    ROUND(AVG(total_amount), 2) AS aov
FROM orders
WHERE status = 'Completed'
GROUP BY order_year, quarter
ORDER BY order_year, quarter;


-- ────────────────────────────────────────────────────────────
-- 10. CUSTOMER LIFETIME VALUE (CLV)
-- ────────────────────────────────────────────────────────────
WITH customer_stats AS (
    SELECT
        o.customer_id,
        c.segment,
        c.city,
        COUNT(DISTINCT o.order_id)      AS num_orders,
        ROUND(SUM(o.total_amount), 2)   AS total_spent,
        ROUND(AVG(o.total_amount), 2)   AS avg_order_value,
        MIN(o.order_date)               AS first_order,
        MAX(o.order_date)               AS last_order,
        CAST(julianday(MAX(o.order_date))
             - julianday(MIN(o.order_date)) AS INTEGER) AS tenure_days
    FROM orders o
    JOIN customers c ON o.customer_id = c.customer_id
    WHERE o.status = 'Completed'
    GROUP BY o.customer_id, c.segment, c.city
)
SELECT
    customer_id,
    segment,
    city,
    num_orders,
    total_spent,
    avg_order_value,
    tenure_days,
    -- Simplified CLV projection (24-month horizon)
    ROUND(
        (total_spent / NULLIF(tenure_days, 0)) * 365.0 * 2,
        2
    ) AS projected_clv_24m
FROM customer_stats
WHERE tenure_days > 0
ORDER BY projected_clv_24m DESC
LIMIT 50;


-- ────────────────────────────────────────────────────────────
-- 11. CITY-LEVEL REVENUE
-- ────────────────────────────────────────────────────────────
SELECT
    city,
    COUNT(DISTINCT customer_id) AS customers,
    COUNT(DISTINCT order_id)    AS orders,
    ROUND(SUM(total_amount), 2) AS revenue,
    ROUND(AVG(total_amount), 2) AS aov
FROM orders
WHERE status = 'Completed'
GROUP BY city
ORDER BY revenue DESC;


-- ────────────────────────────────────────────────────────────
-- 12. ORDER STATUS BREAKDOWN
-- ────────────────────────────────────────────────────────────
SELECT
    status,
    COUNT(*)                        AS order_count,
    ROUND(SUM(total_amount), 2)     AS total_amount,
    ROUND(COUNT(*) * 100.0
          / SUM(COUNT(*)) OVER (), 2) AS pct_of_orders
FROM orders
GROUP BY status
ORDER BY order_count DESC;
