-- One row per MOJ sale record, typed and renamed. No business logic here.
-- TODO (week 5): add the transaction date and reference number once their headers are confirmed.
select
    region,
    city,
    district,
    property_classification,
    safe_cast(price_sar as numeric) as price_sar,
    safe_cast(area_sqm as numeric) as area_sqm,
    source_file,
    loaded_at
from {{ source('raw', 'moj_sales') }}
