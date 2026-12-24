-- 02_cohort_repeat_tickets.sql
-- Tracks monthly SLA compliance trend and identifies repeat-ticket drivers.

WITH monthly_sla AS (
    SELECT
        DATE_TRUNC('month', created_at) AS ticket_month,
        COUNT(*) AS total_tickets,
        SUM(CASE WHEN sla_breached = 0 THEN 1 ELSE 0 END) AS met_sla,
        ROUND(
            100.0 * SUM(CASE WHEN sla_breached = 0 THEN 1 ELSE 0 END) / NULLIF(COUNT(*), 0),
            2
        ) AS sla_compliance_pct,
        ROUND(
            100.0 * SUM(CASE WHEN is_repeat_ticket = 1 THEN 1 ELSE 0 END) / NULLIF(COUNT(*), 0),
            2
        ) AS repeat_ticket_pct
    FROM service_tickets
    GROUP BY DATE_TRUNC('month', created_at)
)
SELECT
    ticket_month,
    total_tickets,
    met_sla,
    sla_compliance_pct,
    ROUND(
        sla_compliance_pct - LAG(sla_compliance_pct) OVER (ORDER BY ticket_month),
        2
    ) AS mom_sla_change_pts,
    repeat_ticket_pct
FROM monthly_sla
ORDER BY ticket_month;
