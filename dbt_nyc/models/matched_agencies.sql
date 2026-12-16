select agency_key, agency_payroll_name, agency_311_code
from {{ source('dw', 'dim_agency') }}
where agency_311_code is not null
