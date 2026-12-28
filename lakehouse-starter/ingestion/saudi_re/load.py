"""Load cleaned Parquet into BigQuery, and (lab only) upload files to GCS.

The BigQuery sandbox has no Cloud Storage and no DML, so the default path is a
batch load job straight from a local Parquet file. Reruns replace the table
(WRITE_TRUNCATE on the first file) instead of deleting rows.
"""

from __future__ import annotations

from pathlib import Path

from saudi_re import config


def upload_to_gcs(local_path: Path, bucket: str, blob_name: str) -> str:
    """Lab only: needs a billed project with the buckets from Terraform."""
    from google.cloud import storage

    client = storage.Client(project=config.GCP_PROJECT_ID)
    client.bucket(bucket).blob(blob_name).upload_from_filename(str(local_path))
    return f"gs://{bucket}/{blob_name}"


def _job_config(replace: bool):
    from google.cloud import bigquery

    return bigquery.LoadJobConfig(
        source_format=bigquery.SourceFormat.PARQUET,
        write_disposition=(
            bigquery.WriteDisposition.WRITE_TRUNCATE if replace else bigquery.WriteDisposition.WRITE_APPEND
        ),
    )


def load_parquet_to_bigquery(source: str | Path, table: str, replace: bool = False) -> None:
    """Load one Parquet file into raw.<table>.

    `source` is a local path (sandbox) or a gs:// URI (lab). Pass replace=True
    for the first file of a run so reruns don't duplicate rows.
    """
    from google.cloud import bigquery

    client = bigquery.Client(project=config.GCP_PROJECT_ID)
    table_id = f"{config.GCP_PROJECT_ID}.{config.BQ_RAW_DATASET}.{table}"
    job_config = _job_config(replace)
    if str(source).startswith("gs://"):
        job = client.load_table_from_uri(str(source), table_id, job_config=job_config)
    else:
        with open(source, "rb") as f:
            job = client.load_table_from_file(f, table_id, job_config=job_config)
    job.result()
