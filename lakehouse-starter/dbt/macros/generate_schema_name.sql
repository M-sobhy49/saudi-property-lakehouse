{# Use the folder's schema (staging, intermediate, marts) as the BigQuery dataset
   name as-is, so it matches the datasets Terraform creates. #}
{% macro generate_schema_name(custom_schema_name, node) -%}
    {%- if custom_schema_name is none -%}{{ target.schema }}{%- else -%}{{ custom_schema_name | trim }}{%- endif -%}
{%- endmacro %}
