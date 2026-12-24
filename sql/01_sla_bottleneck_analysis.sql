-- 01_sla_bottleneck_analysis.sql
-- Identifies top workflow stages driving SLA breaches using CTEs and window functions.

WITH stage_metrics AS (
    SELECT
        region,
        priority,
        workflow_stage,
        COUNT(*) AS total_tickets,
        SUM(CASE WHEN sla_breached = 1 THEN 1 ELSE 0 END) AS breached_tickets,
        AVG(resolution_hours) AS avg_resolution_hours
    FROM service_tickets
    GROUP BY region, priority, workflow_stage
),
ranked_bottlenecks AS (
    SELECT
        region,
        priority,
        workflow_stage,
        total_tickets,
        breached_tickets,
        ROUND(100.0 * breached_tickets / NULLIF(total_tickets, 0), 2) AS breach_rate_pct,
        ROUND(avg_resolution_hours, 2) AS avg_resolution_hours,
        ROUND(
            100.0 * breached_tickets / NULLIF(SUM(breached_tickets) OVER (), 0),
            2
        ) AS share_of_all_breaches_pct,
        DENSE_RANK() OVER (
            ORDER BY breached_tickets DESC, avg_resolution_hours DESC
        ) AS bottleneck_rank
    FROM stage_metrics
)
SELECT
    bottleneck_rank,
    region,
    priority,
    workflow_stage,
    total_tickets,
    breached_tickets,
    breach_rate_pct,
    share_of_all_breaches_pct,
    avg_resolution_hours
FROM ranked_bottlenecks
WHERE bottleneck_rank <= 10
ORDER BY bottleneck_rank;
