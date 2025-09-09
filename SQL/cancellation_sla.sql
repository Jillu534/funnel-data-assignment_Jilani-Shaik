-- Cancellation SLA Check Query
-- Goal: Check if cancellations happened within 60 minutes of order creation
-- Output: total_orders, canceled, violations, violation_rate_pct

WITH parsed AS (
    SELECT
        order_id,
        created_at,
        canceled_at,
        (julianday(canceled_at) - julianday(created_at)) * 24 * 60 AS minutes_diff
    FROM orders
),
agg AS (
    SELECT
        COUNT(*) AS total_orders,
        COUNT(canceled_at) AS canceled,
        SUM(CASE WHEN minutes_diff > 60 THEN 1 ELSE 0 END) AS violations
    FROM parsed
)
SELECT
    total_orders,
    canceled,
    violations,
    ROUND(violations * 100.0 / NULLIF(total_orders, 0), 2) AS violation_rate_pct
FROM agg;
