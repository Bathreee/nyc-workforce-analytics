select 1
where (select count(*) from {{ ref('matched_agencies') }}) <> 10
