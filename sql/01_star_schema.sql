DROP SCHEMA IF EXISTS dw CASCADE;
CREATE SCHEMA dw;

CREATE TABLE dw.dim_agency (
    agency_key SERIAL PRIMARY KEY,
    agency_payroll_name TEXT UNIQUE NOT NULL,
    agency_311_code TEXT
);
INSERT INTO dw.dim_agency (agency_payroll_name, agency_311_code)
SELECT DISTINCT p.agency_name, m.agency_311
FROM raw.payroll_fy2024 p
LEFT JOIN raw.agency_mapping m ON m.agency_payroll = p.agency_name
WHERE p.agency_name IS NOT NULL;

CREATE TABLE dw.dim_job_title (
    title_key SERIAL PRIMARY KEY,
    title_description TEXT UNIQUE NOT NULL
);
INSERT INTO dw.dim_job_title (title_description)
SELECT DISTINCT COALESCE(title_description, 'UNKNOWN') FROM raw.payroll_fy2024;

CREATE TABLE dw.fact_payroll AS
WITH x AS (
    SELECT p.*,
           COUNT(*) OVER (PARTITION BY fiscal_year, payroll_number, agency_name,
               agency_start_date, work_location_borough, title_description,
               leave_status_as_of_june_30, base_salary, pay_basis, regular_hours,
               regular_gross_paid, ot_hours, total_ot_paid, total_other_pay) AS dup_n
    FROM raw.payroll_fy2024 p
)
SELECT x.fiscal_year::int AS fiscal_year,
       x.payroll_number,
       a.agency_key,
       t.title_key,
       x.work_location_borough,
       x.agency_start_date::date AS agency_start_date,
       x.pay_basis,
       x.base_salary,
       x.regular_hours,
       x.regular_gross_paid,
       x.ot_hours,
       x.total_ot_paid,
       x.total_other_pay,
       (x.regular_gross_paid < 0 OR x.total_ot_paid < 0 OR x.ot_hours < 0) AS is_negative_pay,
       (x.total_ot_paid > x.regular_gross_paid) AS is_ot_outlier,
       (x.dup_n > 1) AS is_possible_duplicate
FROM x
JOIN dw.dim_agency a ON a.agency_payroll_name = x.agency_name
JOIN dw.dim_job_title t ON t.title_description = COALESCE(x.title_description, 'UNKNOWN');

CREATE TABLE dw.fact_requests_monthly AS
SELECT agency AS agency_311_code, month, requests
FROM raw.requests_311_monthly_2024;
