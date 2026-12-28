"""Settings read from environment variables (see .env.example)."""

import os
from pathlib import Path

SOURCE_REPO = "https://github.com/civillizard/Saudi-Real-Estate-Data.git"
SOURCE_PATHS = ["moj/sales", "rega", "data/region_mapping.csv", "data/registry_fields.csv"]

DATA_DIR = Path(os.getenv("DATA_DIR", "data"))
SOURCE_DIR = DATA_DIR / "source"
CLEAN_DIR = DATA_DIR / "clean"

GCP_PROJECT_ID = os.getenv("GCP_PROJECT_ID", "")
LANDING_BUCKET = os.getenv("LANDING_BUCKET", "")
CLEAN_BUCKET = os.getenv("CLEAN_BUCKET", "")
BQ_RAW_DATASET = os.getenv("BQ_RAW_DATASET", "raw")

# Which files belong to which source, relative to SOURCE_DIR.
SOURCES = {
    "moj_sales": "moj/sales/MOJ-Sales-*.csv",
    "rega_sales_indicators": "rega/Sales-transaction-*",
    "rega_rental_indicators": "rega/Rental-indicators-*",
}
