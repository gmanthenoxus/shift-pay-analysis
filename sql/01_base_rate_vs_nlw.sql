-- Sub-question 1: how far above the National Living Wage is each job's base hourly pay?
-- Base pay = hourly pay excluding overtime (ASHE Table 14.5a), full-time employees.
-- NLW = GBP 12.71/hr for 21+ from April 2026. ASHE is measured in April each year.
--
-- p10 matters as much as the median: it shows how many people in the job sit
-- right on the legal floor.

WITH nlw AS (
    SELECT value AS nlw FROM rates WHERE measure = 'national_living_wage'
),
base AS (
    SELECT a.soc_code, j.short_name, a.median, a.p10, a.n_jobs_thousands
    FROM ashe a
    JOIN jobs j USING (soc_code)
    WHERE a.measure = 'hourly_pay_excl_overtime'
      AND a.sheet = 'full_time'
)
SELECT
    short_name                               AS job,
    soc_code,
    n_jobs_thousands                         AS jobs_000s,
    ROUND(median, 2)                         AS median_hourly,
    ROUND(median - nlw, 2)                   AS median_above_nlw,
    ROUND(100 * (median / nlw - 1), 1)       AS median_above_nlw_pct,
    ROUND(p10, 2)                            AS p10_hourly,
    ROUND(p10 - nlw, 2)                      AS p10_above_nlw
FROM base, nlw
ORDER BY median_above_nlw;
