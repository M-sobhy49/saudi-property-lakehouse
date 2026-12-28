-- Median and average price per square metre by region (add quarter in week 6).
select
    region,
    property_classification,
    count(*) as deals,
    approx_quantiles(price_per_sqm, 2)[offset(1)] as median_price_per_sqm,
    avg(price_per_sqm) as avg_price_per_sqm,
    sum(price_sar) as total_value_sar
from {{ ref('int_sales_enriched') }}
where not is_suspect
group by region, property_classification
