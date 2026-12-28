"""Fetch public Saudi real estate files, clean them and load BigQuery.

Runs against the free BigQuery sandbox by default (local files, batch load jobs).
Set LANDING_BUCKET and CLEAN_BUCKET in a Google Skills lab to route through GCS.

Airflow 3 TaskFlow API. Heavy imports live inside tasks so the DAG file
parses quickly and the import test runs without cloud libraries.
"""

from __future__ import annotations

from datetime import datetime

from airflow.sdk import dag, task

SOURCES = ["moj_sales", "rega_sales_indicators", "rega_rental_indicators"]


@dag(
    dag_id="saudi_property_pipeline",
    schedule="@monthly",
    start_date=datetime(2026, 12, 1),
    catchup=False,
    tags=["saudi-re", "portfolio"],
)
def saudi_property_pipeline():
    @task
    def fetch_sources() -> None:
        from saudi_re.fetch import fetch

        fetch()

    @task
    def land_raw(source: str) -> list[str]:
        """Lab only: upload source files unchanged to gs://<landing>/raw/<source>/.

        Skipped in the sandbox (LANDING_BUCKET empty); the raw files stay in data/source.
        """
        from saudi_re import config
        from saudi_re.fetch import list_files
        from saudi_re.load import upload_to_gcs

        if not config.LANDING_BUCKET:
            return []
        return [upload_to_gcs(p, config.LANDING_BUCKET, f"raw/{source}/{p.name}") for p in list_files(source)]

    @task
    def clean_and_stage(source: str) -> list[str]:
        """Clean each file to Parquet; in a lab also upload to gs://<clean>/clean/<source>/."""
        from saudi_re import config
        from saudi_re.clean import clean_file, load_region_mapping
        from saudi_re.fetch import list_files
        from saudi_re.load import upload_to_gcs

        mapping = load_region_mapping(config.SOURCE_DIR / "data/region_mapping.csv")
        uris = []
        for p in list_files(source):
            out = clean_file(p, config.CLEAN_DIR / source, mapping)
            if config.CLEAN_BUCKET:
                uris.append(upload_to_gcs(out, config.CLEAN_BUCKET, f"clean/{source}/{out.name}"))
            else:
                uris.append(str(out))
        return uris

    @task
    def load_bigquery(source: str, uris: list[str]) -> None:
        from saudi_re.load import load_parquet_to_bigquery

        for i, uri in enumerate(uris):
            load_parquet_to_bigquery(uri, table=source, replace=(i == 0))

    @task.bash
    def dbt_build() -> str:
        # TODO (week 6): install dbt-bigquery in the Airflow image, or keep running `make dbt-build`.
        return "echo 'run: cd dbt && dbt build'"

    fetched = fetch_sources()
    loads = []
    for source in SOURCES:
        raw = land_raw.override(task_id=f"land_raw_{source}")(source)
        clean = clean_and_stage.override(task_id=f"clean_{source}")(source)
        load = load_bigquery.override(task_id=f"load_{source}")(source, clean)
        fetched >> raw >> clean
        loads.append(load)
    loads >> dbt_build()


saudi_property_pipeline()
