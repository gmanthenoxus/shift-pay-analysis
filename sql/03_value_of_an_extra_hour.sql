-- Sub-question 3: what is one extra hour actually worth after deductions,
-- and how many hours does each job need to match the UK median full-time week?
--
-- Full-time employees, April 2026 pay, 2026/27 tax rules (England, Wales, NI).
-- Assumptions, stated so they can be challenged:
-- * The extra hour is paid at the job's median gross hourly rate (query 2
--   shows overtime carries almost no premium in these jobs).
-- * Marginal deductions depend on the band the job's median annual pay sits
--   in: 20% tax + 8% NI between GBP 12,570 and 50,270.
-- * UC column: a claimant whose earnings are already above their work
--   allowance loses 55% of each extra net pound. Not every worker claims UC.
-- * Pension contributions and student loans are ignored (they vary by person).

WITH r AS (
    SELECT
        MAX(CASE WHEN measure = 'personal_allowance'      THEN value END) AS pa,
        MAX(CASE WHEN measure = 'basic_rate_band'         THEN value END) AS brb,
        MAX(CASE WHEN measure = 'basic_rate'              THEN value END) AS basic_rate,
        MAX(CASE WHEN measure = 'ni_primary_threshold'    THEN value END) AS ni_pt,
        MAX(CASE WHEN measure = 'ni_main_rate'            THEN value END) AS ni_main,
        MAX(CASE WHEN measure = 'ni_upper_earnings_limit' THEN value END) AS ni_uel,
        MAX(CASE WHEN measure = 'ni_upper_rate'           THEN value END) AS ni_upper,
        MAX(CASE WHEN measure = 'uc_taper'                THEN value END) AS uc_taper
    FROM rates
),
m AS (
    SELECT
        soc_code,
        MAX(CASE WHEN measure = 'hourly_pay_gross' THEN median END) AS hourly_gross,
        MAX(CASE WHEN measure = 'annual_pay_gross' THEN median END) AS annual_gross,
        MAX(CASE WHEN measure = 'weekly_pay_gross' THEN median END) AS weekly_gross,
        MAX(CASE WHEN measure = 'paid_hours_total' THEN median END) AS weekly_hours
    FROM ashe
    WHERE sheet = 'full_time'
    GROUP BY soc_code
),
uk AS (
    SELECT weekly_gross AS uk_weekly_gross FROM m WHERE soc_code = 'ALL'
),
k AS (
    SELECT
        m.*,
        -- share of an extra pound kept, from the band the median annual pay is in
        1
          - CASE WHEN m.annual_gross > r.pa AND m.annual_gross <= r.pa + r.brb
                 THEN r.basic_rate ELSE 0 END
          - CASE WHEN m.annual_gross > r.ni_pt AND m.annual_gross <= r.ni_uel THEN r.ni_main
                 WHEN m.annual_gross > r.ni_uel THEN r.ni_upper ELSE 0 END
          AS keep_rate,
        r.uc_taper
    FROM m, r
)
SELECT
    COALESCE(j.short_name, 'All employees')               AS job,
    k.soc_code,
    ROUND(k.annual_gross, 0)                              AS median_annual_gross,
    ROUND(k.hourly_gross, 2)                              AS hourly_gross,
    ROUND(100 * k.keep_rate, 0)                           AS pence_kept_per_pound,
    ROUND(k.hourly_gross * k.keep_rate, 2)                AS net_per_extra_hour,
    ROUND(100 * k.keep_rate * (1 - k.uc_taper), 0)        AS pence_kept_on_uc,
    ROUND(k.hourly_gross * k.keep_rate * (1 - k.uc_taper), 2) AS net_per_extra_hour_on_uc,
    k.weekly_hours                                        AS median_weekly_hours,
    ROUND(k.weekly_gross, 2)                              AS median_weekly_gross,
    -- Extra hours, at this job's median hourly rate, needed to close the gap
    -- between this job's median week and the UK median full-time week.
    -- (Not uk_weekly / hourly: a median of hourly rates is not weekly pay /
    -- weekly hours, so that version overstates the gap.)
    ROUND((uk.uk_weekly_gross - k.weekly_gross) / k.hourly_gross, 1) AS extra_hours_to_match_uk_median,
    ROUND(k.weekly_hours + (uk.uk_weekly_gross - k.weekly_gross) / k.hourly_gross, 1) AS implied_weekly_hours
FROM k
CROSS JOIN uk
LEFT JOIN jobs j USING (soc_code)
WHERE j.soc_code IS NOT NULL OR k.soc_code = 'ALL'
ORDER BY extra_hours_to_match_uk_median DESC;
