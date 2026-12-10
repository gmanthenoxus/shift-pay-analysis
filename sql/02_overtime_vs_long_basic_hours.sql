-- Sub-question 2: how much of weekly pay comes from overtime, and is that
-- even where the extra hours are?
--
-- Full-time employees, April 2026.
--
-- Two ONS quirks shape this query:
-- 1. Overtime medians and percentiles look like they are taken only across jobs
--    that had overtime (median > mean is impossible otherwise). The MEAN is
--    across all jobs, so the share of pay from overtime uses means:
--    mean overtime pay / mean gross weekly pay.
-- 2. Many shift jobs contract long hours as BASIC time at flat rate. Those
--    hours never show up as overtime, so we also look at the spread of basic
--    paid hours (p75, p90) against a 37.5-hour standard week.

WITH m AS (
    SELECT
        soc_code,
        MAX(CASE WHEN measure = 'weekly_pay_gross'         THEN mean   END) AS mean_weekly_gross,
        MAX(CASE WHEN measure = 'overtime_pay'             THEN mean   END) AS mean_overtime_pay,
        MAX(CASE WHEN measure = 'paid_hours_overtime'      THEN mean   END) AS mean_overtime_hours,
        MAX(CASE WHEN measure = 'paid_hours_basic'         THEN median END) AS median_basic_hours,
        MAX(CASE WHEN measure = 'paid_hours_basic'         THEN p75    END) AS p75_basic_hours,
        MAX(CASE WHEN measure = 'paid_hours_basic'         THEN p90    END) AS p90_basic_hours,
        MAX(CASE WHEN measure = 'hourly_pay_gross'         THEN median END) AS median_hourly_gross,
        MAX(CASE WHEN measure = 'hourly_pay_excl_overtime' THEN median END) AS median_hourly_excl_ot
    FROM ashe
    WHERE sheet = 'full_time'
    GROUP BY soc_code
)
SELECT
    COALESCE(j.short_name, 'All employees')                      AS job,
    m.soc_code,
    ROUND(100 * m.mean_overtime_pay / m.mean_weekly_gross, 1)    AS overtime_share_of_pay_pct,
    ROUND(m.mean_overtime_hours, 1)                              AS mean_overtime_hours,
    m.median_basic_hours,
    m.p75_basic_hours,
    m.p90_basic_hours,
    ROUND(m.p90_basic_hours - 37.5, 1)                           AS p90_basic_hours_over_37_5,
    -- If overtime paid a real premium, gross hourly would sit well above
    -- hourly excluding overtime. A gap of a few pence means it barely does.
    ROUND(m.median_hourly_gross - m.median_hourly_excl_ot, 2)    AS overtime_uplift_per_hour
FROM m
LEFT JOIN jobs j USING (soc_code)
WHERE j.soc_code IS NOT NULL OR m.soc_code = 'ALL'
ORDER BY p90_basic_hours DESC;
