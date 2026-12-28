-- REGA sales indicators. Column names depend on the files: inspect raw.rega_sales_indicators first.
select
    *
from {{ source('raw', 'rega_sales_indicators') }}
