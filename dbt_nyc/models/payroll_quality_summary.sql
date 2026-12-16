select
    count(*) as total_rows,
    count(*) filter (where is_negative_pay) as negative_pay_rows,
    count(*) filter (where is_ot_outlier) as ot_outlier_rows,
    count(*) filter (where is_possible_duplicate) as duplicate_rows
from {{ source('dw', 'fact_payroll') }}
