.PHONY: setup test lint fetch-data tf-init tf-plan tf-apply tf-destroy airflow-up airflow-down dbt-build

setup:
	python3 -m venv .venv && .venv/bin/pip install -e ".[dev,dbt]"

test:
	.venv/bin/pytest -q

lint:
	.venv/bin/ruff check . && terraform -chdir=terraform fmt -check

fetch-data:
	PYTHONPATH=ingestion .venv/bin/python -m saudi_re.fetch

tf-init:
	terraform -chdir=terraform init

tf-plan:
	terraform -chdir=terraform plan -out=tfplan

tf-apply:
	terraform -chdir=terraform apply tfplan

tf-destroy:
	terraform -chdir=terraform destroy

airflow-up:
	docker compose -f airflow/docker-compose.yml up -d

airflow-down:
	docker compose -f airflow/docker-compose.yml down

dbt-build:
	cd dbt && ../.venv/bin/dbt build
