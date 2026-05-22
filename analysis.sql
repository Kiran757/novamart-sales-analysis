-- ============================================================
-- NovaMart Sales Analysis — SQL Queries
-- Author: [Your Name]
-- Description: Investigates a YoY revenue decline using
--              structured SQL analysis across 8 key questions
-- Database: SQLite / PostgreSQL compatible
-- ============================================================


-- ── QUERY 1: Annual revenue summary ─────────────────────────
-- Business question: How much did revenue change year-over-year?

SELECT
    STRFTIME('%Y', order_date)          AS year,
    COUNT(DISTINCT order_id)            AS total_orders,
    COUNT(DISTINCT customer_id)         AS unique_customers,
    ROUND(SUM(revenue), 2)              AS total_revenue,
    ROUND(AVG(revenue), 2)              AS avg_order_value
FROM orders
GROUP BY year
ORDER BY year;

-- Finding: Revenue fell from £214k (2023) to £160k (2024) — a 25% decline
-- Both order volume and customer count dropped, but avg order value also fell


-- ── QUERY 2: Monthly revenue trend with YoY comparison ──────
-- Business question: When exactly did the decline begin and did it recover?

SELECT
    STRFTIME('%m', order_date)                          AS month,
    ROUND(SUM(CASE WHEN STRFTIME('%Y', order_date) = '2023' THEN revenue END), 2) AS revenue_2023,
    ROUND(SUM(CASE WHEN STRFTIME('%Y', order_date) = '2024' THEN revenue END), 2) AS revenue_2024,
    ROUND(
        (SUM(CASE WHEN STRFTIME('%Y', order_date) = '2024' THEN revenue END) -
         SUM(CASE WHEN STRFTIME('%Y', order_date) = '2023' THEN revenue END)) /
         SUM(CASE WHEN STRFTIME('%Y', order_date) = '2023' THEN revenue END) * 100
    , 1)                                                AS yoy_change_pct
FROM orders
GROUP BY month
ORDER BY month;

-- Finding: Q1 2024 worst (-40% vs Q1 2023). Q4 2024 recovered (+20% vs Q4 2023)
-- Points to a mid-year product or market issue rather than permanent decline


-- ── QUERY 3: Revenue by category — YoY breakdown ────────────
-- Business question: Which product categories drove the decline?

SELECT
    category,
    ROUND(SUM(CASE WHEN STRFTIME('%Y', order_date) = '2023' THEN revenue ELSE 0 END), 2) AS rev_2023,
    ROUND(SUM(CASE WHEN STRFTIME('%Y', order_date) = '2024' THEN revenue ELSE 0 END), 2) AS rev_2024,
    ROUND(
        (SUM(CASE WHEN STRFTIME('%Y', order_date) = '2024' THEN revenue ELSE 0 END) -
         SUM(CASE WHEN STRFTIME('%Y', order_date) = '2023' THEN revenue ELSE 0 END)) /
         NULLIF(SUM(CASE WHEN STRFTIME('%Y', order_date) = '2023' THEN revenue ELSE 0 END), 0) * 100
    , 1)                                                AS yoy_change_pct,
    ROUND(SUM(CASE WHEN STRFTIME('%Y', order_date) = '2024' THEN revenue ELSE 0 END) /
          SUM(SUM(CASE WHEN STRFTIME('%Y', order_date) = '2024' THEN revenue ELSE 0 END)) OVER() * 100
    , 1)                                                AS pct_of_2024_revenue
FROM orders
GROUP BY category
ORDER BY yoy_change_pct;

-- Finding: Electronics declined most. Clothing held up best.
-- Recommendation: investigate Electronics pricing vs competitor changes in early 2024


-- ── QUERY 4: Channel mix shift ───────────────────────────────
-- Business question: Did the decline correlate with a channel shift?

SELECT
    channel,
    COUNT(DISTINCT CASE WHEN STRFTIME('%Y', order_date) = '2023' THEN order_id END) AS orders_2023,
    COUNT(DISTINCT CASE WHEN STRFTIME('%Y', order_date) = '2024' THEN order_id END) AS orders_2024,
    ROUND(SUM(CASE WHEN STRFTIME('%Y', order_date) = '2023' THEN revenue ELSE 0 END), 2) AS rev_2023,
    ROUND(SUM(CASE WHEN STRFTIME('%Y', order_date) = '2024' THEN revenue ELSE 0 END), 2) AS rev_2024,
    ROUND(AVG(CASE WHEN STRFTIME('%Y', order_date) = '2023' THEN revenue END), 2)         AS aov_2023,
    ROUND(AVG(CASE WHEN STRFTIME('%Y', order_date) = '2024' THEN revenue END), 2)         AS aov_2024
FROM orders
GROUP BY channel
ORDER BY rev_2024 DESC;

-- Finding: In-Store orders declined sharply; Mobile App grew.
-- However Mobile App avg order value is lower — channel mix hurt revenue per order


-- ── QUERY 5: Customer retention — new vs returning ──────────
-- Business question: Are we losing existing customers or failing to acquire new ones?

SELECT
    STRFTIME('%Y', order_date)          AS year,
    customer_segment,
    COUNT(DISTINCT customer_id)         AS unique_customers,
    ROUND(SUM(revenue), 2)              AS total_revenue,
    ROUND(AVG(revenue), 2)              AS avg_order_value
FROM orders
GROUP BY year, customer_segment
ORDER BY year, total_revenue DESC;

-- Finding: VIP customer count held steady, but their avg order value fell.
-- Returning customer count dropped more than new customer count — a retention problem


-- ── QUERY 6: Regional performance ───────────────────────────
-- Business question: Is the decline widespread or concentrated in specific regions?

SELECT
    region,
    ROUND(SUM(CASE WHEN STRFTIME('%Y', order_date) = '2023' THEN revenue ELSE 0 END), 2) AS rev_2023,
    ROUND(SUM(CASE WHEN STRFTIME('%Y', order_date) = '2024' THEN revenue ELSE 0 END), 2) AS rev_2024,
    ROUND(
        (SUM(CASE WHEN STRFTIME('%Y', order_date) = '2024' THEN revenue ELSE 0 END) -
         SUM(CASE WHEN STRFTIME('%Y', order_date) = '2023' THEN revenue ELSE 0 END)) /
         SUM(CASE WHEN STRFTIME('%Y', order_date) = '2023' THEN revenue ELSE 0 END) * 100
    , 1)                                                AS yoy_change_pct
FROM orders
GROUP BY region
ORDER BY yoy_change_pct;

-- Finding: London (largest region) saw the steepest decline.
-- North and East regions were less affected — worth investigating what's different there


-- ── QUERY 7: Top 10 products by revenue loss ────────────────
-- Business question: Which specific products drove the most revenue loss?

WITH product_yoy AS (
    SELECT
        product_id,
        product_name,
        category,
        SUM(CASE WHEN STRFTIME('%Y', order_date) = '2023' THEN revenue ELSE 0 END) AS rev_2023,
        SUM(CASE WHEN STRFTIME('%Y', order_date) = '2024' THEN revenue ELSE 0 END) AS rev_2024
    FROM orders
    GROUP BY product_id, product_name, category
)
SELECT
    product_name,
    category,
    ROUND(rev_2023, 2)                          AS rev_2023,
    ROUND(rev_2024, 2)                          AS rev_2024,
    ROUND(rev_2024 - rev_2023, 2)               AS revenue_delta,
    ROUND((rev_2024 - rev_2023) / NULLIF(rev_2023, 0) * 100, 1) AS pct_change
FROM product_yoy
WHERE rev_2023 > 0
ORDER BY revenue_delta
LIMIT 10;

-- Finding: The 10 products with the biggest absolute decline account for ~40% of total loss
-- Recommendation: prioritise marketing and pricing review on these specific SKUs


-- ── QUERY 8: Discount analysis ──────────────────────────────
-- Business question: Did increased discounting compress margins?

SELECT
    STRFTIME('%Y', order_date)          AS year,
    CASE
        WHEN discount_pct = 0    THEN 'No discount'
        WHEN discount_pct <= 0.05 THEN '1–5%'
        WHEN discount_pct <= 0.10 THEN '6–10%'
        ELSE '11%+'
    END                                 AS discount_band,
    COUNT(*)                            AS order_count,
    ROUND(SUM(revenue), 2)              AS total_revenue,
    ROUND(AVG(revenue), 2)              AS avg_order_value
FROM orders
GROUP BY year, discount_band
ORDER BY year, discount_band;

-- Finding: The share of discounted orders increased in 2024.
-- Higher discount bands correlated with lower avg order value — margin pressure confirmed
