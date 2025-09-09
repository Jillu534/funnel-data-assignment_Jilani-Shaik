-- Intent Distribution Query
-- Goal: Compute % share of detected_intent (NULL/empty → 'unknown')
-- Also identify top 2 intents most correlated with Purchase
-- Output: intent, count, pct_of_total

WITH cleaned AS (
    SELECT
        session_id,
        COALESCE(NULLIF(detected_intent, ''), 'unknown') AS intent
    FROM messages
),
intent_counts AS (
    SELECT
        intent,
        COUNT(*) AS count,
        ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM cleaned), 2) AS pct_of_total
    FROM cleaned
    GROUP BY intent
),
joined AS (
    SELECT
        c.intent,
        COUNT(DISTINCT o.order_id) AS purchase_sessions
    FROM cleaned c
    LEFT JOIN orders o
        ON c.session_id = o.session_id
       AND o.order_id IS NOT NULL
    GROUP BY c.intent
)
SELECT
    i.intent,
    i.count,
    i.pct_of_total,
    j.purchase_sessions
FROM intent_counts i
LEFT JOIN joined j
    ON i.intent = j.intent
ORDER BY i.count DESC;
