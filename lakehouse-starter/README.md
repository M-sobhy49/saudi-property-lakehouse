# Saudi property lakehouse on GCP

A small, real lakehouse on Google Cloud built on public Saudi real estate data. Terraform creates the cloud resources, Airflow loads the Ministry of Justice (MOJ) sale records and REGA market indicators, and dbt turns them into price per square metre by region and quarter, ready for a Looker Studio dashboard.

> Status: starter skeleton. Every file is a small working stub to be filled in during weeks 1 to 8 of the learning plan.

## Goal

Show, in one repository a hiring manager can open, that I can:

- create GCP resources as code with **Terraform** (GCS, BigQuery, a service account with least-privilege roles)
- orchestrate ingestion with **Airflow**
- clean messy Arabic source files in **Python**: Arabic headers, thousands separators, mixed date formats, Hijri dates, region name variants
- model data in **BigQuery** with **dbt** (staging, intermediate, marts, tests)
- keep it free: it runs in the BigQuery sandbox, which needs no card or billing account; the parts that need billing (Cloud Storage, a service account) are an optional lab mode

## Architecture

```mermaid
flowchart LR
    A[Public CSVs<br/>MOJ sales, REGA indicators] -->|fetch| B[Airflow DAG<br/>on your laptop]
    B -->|clean: headers, numbers, dates, regions| D[Local Parquet]
    D -->|batch load job| E[(BigQuery sandbox<br/>raw dataset)]
    B -.lab mode only.-> C[(GCS landing and clean buckets)]
    E -->|dbt staging| F[(staging)]
    F -->|dbt intermediate| G[(intermediate)]
    G -->|dbt marts| H[(marts)]
    H --> I[Looker Studio dashboard]
    T[Terraform] -.creates.-> E & F & G & H
    T -.lab mode only.-> C & S[Service account]
```

More detail and the design choices are in [docs/architecture.md](docs/architecture.md).

## Data sources

| Source | What it holds | Used for |
|---|---|---|
| [Saudi Real Estate Open Data](https://github.com/civillizard/Saudi-Real-Estate-Data) (community collection) | MOJ quarterly sale records (`moj/sales/MOJ-Sales-*.csv`), REGA sales and rental indicators (`rega/`), a region name mapping (`data/region_mapping.csv`) | Main input |
| [REGA open data page](https://rega.gov.sa/en/open-data/lates-open-data/) | The original REGA files | Checking the collection against the source |

The data is published under the KSA Open Data License: credit MOJ or REGA, keep raw government files unchanged, and label derived numbers as your own analysis. This repo keeps raw files untouched in `raw/` and writes cleaned copies elsewhere. Only public open data goes in this repo.

## Repository layout

```
.
├── terraform/          GCS buckets, BigQuery datasets, service account, IAM
├── airflow/
│   ├── dags/           saudi_property_pipeline.py
│   └── docker-compose.yml   local Airflow (standalone)
├── ingestion/saudi_re/ fetch, clean and load code, called by the DAG
├── dbt/                dbt project: staging -> intermediate -> marts
├── tests/              unit tests for the cleaning code, DAG import test
├── docs/               architecture notes
├── .github/workflows/  CI: lint, tests, terraform fmt/validate
└── Makefile            shortcuts for everything below
```

## How to run

Prerequisites: a BigQuery sandbox project (no card or billing account), the `gcloud` CLI, Terraform 1.6+, Docker, Python 3.11+.

```bash
# 1. Python env and tests (no cloud needed)
make setup
make test

# 2. Get the public data (sparse clone of only the folders we use)
make fetch-data

# 3. Create the BigQuery datasets in your sandbox (60-day table expiry, the sandbox limit)
gcloud auth application-default login
cp terraform/terraform.tfvars.example terraform/terraform.tfvars   # set project_id
make tf-init tf-plan tf-apply

# 4. Run Airflow locally and trigger the DAG
cp .env.example .env            # set GCP_PROJECT_ID; leave the bucket names empty in the sandbox
make airflow-up                 # UI on http://localhost:8080
# trigger "saudi_property_pipeline" in the UI

# 5. Build the models
cp dbt/profiles.yml.example ~/.dbt/profiles.yml
make dbt-build

# 6. Optional: tear down (the sandbox is free, but tables expire after 60 days anyway)
make tf-destroy
```

### Sandbox limits and lab mode

The BigQuery sandbox gives 10 GiB of storage, 1 TiB of queries a month, tables that expire after 60 days, and no streaming or DML. So the pipeline uses batch load jobs from local files, reruns replace tables instead of deleting rows, and dbt builds tables and views (no incremental models or MERGE). When tables expire, rerun the DAG.

The Cloud Storage buckets and the pipeline service account need billing. Practise them in a Google Skills lab project:

```bash
terraform -chdir=terraform apply -var project_id=LAB_PROJECT_ID -var enable_lab_resources=true -var table_expiration_days=null
```

Then set `LANDING_BUCKET` and `CLEAN_BUCKET` in `.env` from `terraform output`, and the DAG routes files through GCS.

## Roadmap (tied to the learning plan)

| Plan weeks | Milestone | Done when |
|---|---|---|
| 1 to 2 | Terraform basics | `terraform apply` creates the datasets in the sandbox, `terraform destroy` removes them; buckets practised in a lab |
| 3 | Ingestion | `fetch` + `clean` turn one MOJ quarter into a clean Parquet file; unit tests pass |
| 4 | Airflow | The DAG cleans every quarter and loads BigQuery with batch load jobs |
| 5 | dbt staging and intermediate | `stg_` models typed and tested; regions normalised |
| 6 | dbt marts | `fct_price_per_sqm_region_quarter` built with tests; Terraform remote state in GCS practised in a lab |
| 7 | Dashboard and CI | Looker Studio dashboard linked here; CI runs `terraform plan` on pull requests |
| 8 | Polish | README screenshots, diagram, "what I'd change for production"; repo public |
| Stretch | Iceberg | Clean layer written as BigLake Iceberg tables (needs GCS, so lab mode) |

## What I'd change for production

- Remote state with locking, separate dev and prod workspaces
- A billed project with the GCS landing zone and a dedicated service account (lab mode on by default)
- Workload Identity Federation for CI instead of service account keys
- Cloud Composer or Airflow on Kubernetes instead of local Docker
- Data quality checks with alerting, and partitioned, clustered fact tables

## Credits

Data: Ministry of Justice and Real Estate General Authority, via the KSA Open Data License. Derived tables and charts in this repo are my own analysis, not official statistics.
