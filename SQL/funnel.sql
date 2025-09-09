-- Funnel Conversion Query
-- Goal: Build Loaded → Interact → Clicks → Purchase funnel by device
-- Output: step, users, conv_from_prev_pct, conv_from_start_pct, device
-- Note: Plausible drop-off reasons will be added in INSIGHTS.md

WITH step_counts AS (
    SELECT
        device,
        event_name AS step,
        COUNT(DISTINCT user_id) AS users
    FROM events
    WHERE event_name IN ('Loaded', 'Interact', 'Clicks', 'Purchase')
    GROUP BY device, event_name
),
ordered AS (
    SELECT
        device,
        step,
        users,
        ROW_NUMBER() OVER (PARTITION BY device ORDER BY
            CASE step
                WHEN 'Loaded' THEN 1
                WHEN 'Interact' THEN 2
                WHEN 'Clicks' THEN 3
                WHEN 'Purchase' THEN 4
            END
        ) AS step_order
    FROM step_counts
)
SELECT
    o1.device,
    o1.step,
    o1.users,
    ROUND(
        (o1.users * 100.0) / NULLIF(o2.users, 0), 2
    ) AS conv_from_prev_pct,
    ROUND(
        (o1.users * 100.0) / NULLIF(first_step.users, 0), 2
    ) AS conv_from_start_pct
FROM ordered o1
LEFT JOIN ordered o2
    ON o1.device = o2.device
   AND o1.step_order = o2.step_order + 1
JOIN (
    SELECT device, users
    FROM ordered
    WHERE step = 'Loaded'
) first_step
    ON o1.device = first_step.device
ORDER BY o1.device, o1.step_order;
