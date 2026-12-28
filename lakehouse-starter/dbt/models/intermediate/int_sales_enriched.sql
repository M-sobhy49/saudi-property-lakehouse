-- Adds price per square metre and flags rows that are unlikely to be real sales.
-- TODO (week 5): add transaction_quarter from the parsed date.
select
    *,
    safe_divide(price_sar, area_sqm) as price_per_sqm,
    (area_sqm <= 0 or price_sar <= 0) as is_suspect
from {{ ref('stg_moj_sales') }}
