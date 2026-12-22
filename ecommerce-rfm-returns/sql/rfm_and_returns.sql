USE ecommerce_analytics;

-- QUERY 1: RFM Customer Segmentation using NTILE(4)
WITH customer_metrics AS (
    SELECT 
        o.customer_id,
        DATEDIFF('2026-01-01', MAX(o.order_date)) AS recency_days,
        COUNT(DISTINCT o.order_id) AS frequency,
        ROUND(SUM(oi.line_total), 2) AS monetary
    FROM orders o
    JOIN order_items oi ON o.order_id = oi.order_id
    GROUP BY o.customer_id
),
rfm_scores AS (
    SELECT 
        *,
        NTILE(4) OVER (ORDER BY recency_days DESC) AS r_score,
        NTILE(4) OVER (ORDER BY frequency ASC) AS f_score,
        NTILE(4) OVER (ORDER BY monetary ASC) AS m_score
    FROM customer_metrics
)
SELECT 
    customer_id,
    recency_days,
    frequency,
    monetary,
    CASE 
        WHEN r_score >= 3 AND f_score >= 3 AND m_score >= 3 THEN 'Champions'
        WHEN r_score >= 3 AND f_score >= 2 THEN 'Loyal'
        WHEN r_score <= 2 AND f_score >= 2 THEN 'At-Risk'
        ELSE 'Lost'
    END AS customer_segment
FROM rfm_scores
ORDER BY monetary DESC;

-- QUERY 2: High-Return SKU Detection (>15% Return Rate)
SELECT 
    p.product_id,
    p.product_name,
    p.category,
    COUNT(oi.order_item_id) AS total_sold,
    COUNT(r.return_id) AS total_returned,
    ROUND(100.0 * COUNT(r.return_id) / COUNT(oi.order_item_id), 2) AS return_rate_pct
FROM products p
JOIN order_items oi ON p.product_id = oi.product_id
LEFT JOIN returns r ON oi.order_item_id = r.order_item_id
GROUP BY p.product_id, p.product_name, p.category
HAVING return_rate_pct > 15.0
ORDER BY return_rate_pct DESC;
