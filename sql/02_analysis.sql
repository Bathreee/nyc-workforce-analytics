-- 1. Overtime Dependency Index by agency (validated against pandas)
SELECT m.agency_311, COUNT(*) AS employees,
       ROUND((100*SUM(p.total_ot_paid)/SUM(p.regular_gross_paid))::numeric,1) AS ot_pct
FROM raw.payroll_fy2024 p
JOIN raw.agency_mapping m ON m.agency_payroll = p.agency_name
GROUP BY m.agency_311
ORDER BY ot_pct DESC;

-- 2. Overtime concentration: share of overtime pay going to top 5% earners (window function)
WITH ranked AS (
    SELECT total_ot_paid, NTILE(20) OVER (ORDER BY total_ot_paid DESC) AS bucket
    FROM dw.fact_payroll
    WHERE total_ot_paid > 0 AND NOT is_negative_pay
)
SELECT COUNT(*) AS employees_with_ot,
       ROUND((100*SUM(total_ot_paid) FILTER (WHERE bucket = 1)/SUM(total_ot_paid))::numeric,1) AS top5pct_share_of_ot
FROM ranked;

-- 3. Overtime concentration by agency: share of overtime going to top 5% earners within each agency
WITH r AS (
    SELECT a.agency_311_code, f.total_ot_paid,
           NTILE(20) OVER (PARTITION BY f.agency_key ORDER BY f.total_ot_paid DESC) AS bucket
    FROM dw.fact_payroll f
    JOIN dw.dim_agency a ON a.agency_key = f.agency_key
    WHERE a.agency_311_code IS NOT NULL AND f.total_ot_paid > 0 AND NOT f.is_negative_pay
)
SELECT agency_311_code, COUNT(*) AS employees_with_ot,
       ROUND((100*SUM(total_ot_paid) FILTER (WHERE bucket = 1)/SUM(total_ot_paid))::numeric,1) AS top5pct_share
FROM r
GROUP BY agency_311_code
ORDER BY top5pct_share DESC;
