USE ecommerce_analytics;

-- 1. Run BEFORE creating index (Benchmark baseline)
EXPLAIN ANALYZE
SELECT 
    o.customer_id,
    COUNT(o.order_id) AS recent_orders,
    SUM(oi.line_total) AS recent_spend
FROM orders o
JOIN order_items oi ON o.order_id = oi.order_id
WHERE o.customer_id BETWEEN 1050 AND 1250
  AND o.order_date >= '2025-09-01'
GROUP BY o.customer_id;

-- 2. Create composite index
CREATE INDEX idx_customer_order_date ON orders (customer_id, order_date);

-- 3. Run AFTER creating index (Verify performance improvement)
EXPLAIN ANALYZE
SELECT 
    o.customer_id,
    COUNT(o.order_id) AS recent_orders,
    SUM(oi.line_total) AS recent_spend
FROM orders o
JOIN order_items oi ON o.order_id = oi.order_id
WHERE o.customer_id BETWEEN 1050 AND 1250
  AND o.order_date >= '2025-09-01'
GROUP BY o.customer_id;
