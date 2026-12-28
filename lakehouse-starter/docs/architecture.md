# Architecture notes

## Flow

1. **Fetch.** A sparse `git clone` of the public collection pulls `moj/sales/`, `rega/` and `data/region_mapping.csv` into `data/source/`. Files are UTF-8 CSV, mostly with a BOM.
2. **Keep raw.** Source files stay unchanged in `data/source/`. The licence asks that raw government data stay unmodified, so nothing is ever rewritten there. In lab mode they are also uploaded to `gs://<landing-bucket>/raw/<source>/<file>`.
3. **Clean.** Python (`ingestion/saudi_re/clean.py`) reads each file and:
   - maps Arabic headers to English snake_case names (`المنطقة` -> `region`, `السعر` -> `price_sar`, `المساحة` -> `area_sqm`, ...)
   - strips thousands separators (`1,800,000` -> `1800000`)
   - parses dates in either `YYYY/MM/DD` or `M/D/YYYY`, and converts Hijri dates (Umm al-Qura) only when no Gregorian date exists
   - normalises region spellings with `region_mapping.csv`
   - adds `source_file` and `loaded_at` columns for lineage
   - writes Parquet to `data/clean/<source>/` (and to `gs://<clean-bucket>/clean/<source>/` in lab mode)
4. **Load.** Batch load jobs put the Parquet files into the BigQuery `raw` dataset, one table per source. The first file of a run replaces the table and the rest append, so reruns don't duplicate rows without needing DML, which the sandbox doesn't allow.
5. **Model.** dbt builds:
   - `staging`: one view per source, types and names only
   - `intermediate`: sales joined to region and quarter, outliers flagged
   - `marts`: `fct_price_per_sqm_region_quarter` for the dashboard
6. **Serve.** Looker Studio reads the marts dataset.

## Design choices

| Choice | Why | Revisit when |
|---|---|---|
| Native BigQuery tables first, Iceberg later | Fewer moving parts, and BigLake Iceberg needs GCS, which the sandbox lacks | Try it in a lab after the dbt marts work |
| Clean in Python, model in dbt | Arabic header and date fixes are easier to unit test in Python; business logic stays in SQL | Never, it's a clean split |
| Local Airflow in Docker, not Cloud Composer | Composer costs money every hour it runs; local Airflow is free | If you want Composer experience for the exam, run it for a day and destroy it |
| BigQuery sandbox by default | No card or billing account needed; Terraform only creates datasets there | If you get a billed project |
| Buckets and service account behind `enable_lab_resources` | They need billing; practise them in a Google Skills lab project | Turn on by default in a billed project |
| 60-day table and partition expiry in code | The sandbox sets both itself; declaring them stops Terraform drift | Set `table_expiration_days = null` in a billed project |
| One service account for the pipeline (lab mode) | Least privilege: dataset-level BigQuery editor, bucket-level object admin, project-level job user | Production would split loader and transformer |
| `force_destroy = true` | You will create and destroy often while learning | Never in production |
| US location by default | Widest service availability | Switch `location` to `me-central2` (Dammam) to talk about Saudi data residency |

## Cost guardrails

- The sandbox is free: 10 GiB of storage, 1 TiB of queries a month. Check storage in the console before loading every year of data.
- Partition the fact table by quarter and keep dashboards on the marts dataset only.
- In a lab project, destroy before the lab timer ends.

## Open questions to settle while building

- Exact column headers per year: check `data/registry_fields.csv` in the source collection; the 2023 files have extra columns.
- Which date column to treat as the transaction date when both Gregorian and Hijri exist.
- Whether REGA indicator files share region names with MOJ, or need their own mapping.
