"""Cleaning rules for the Arabic source files.

Keep these functions pure (no cloud calls) so they are easy to unit test.
"""

from __future__ import annotations

import re
from datetime import date, datetime
from pathlib import Path

# Arabic header -> English column. Confirmed headers only; extend this from
# data/registry_fields.csv in the source collection (week 3).
HEADER_MAP = {
    "المنطقة": "region",
    "المدينة": "city",
    "الحي": "district",
    "السعر": "price_sar",
    "المساحة": "area_sqm",
    "تصنيف العقار": "property_classification",
    "نوع العقار": "property_type",
    "تاريخ القرارهجري": "decision_date_hijri",
}

_ARABIC_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")


def normalise_header(name: str) -> str:
    """Map a raw header to snake_case English, falling back to a safe slug."""
    name = name.replace("\ufeff", "").strip()
    if name in HEADER_MAP:
        return HEADER_MAP[name]
    slug = re.sub(r"\W+", "_", name, flags=re.UNICODE).strip("_").lower()
    return slug or "unnamed"


def parse_number(value) -> float | None:
    """'1,800,000' -> 1800000.0; Arabic-Indic digits and separators, and blanks handled."""
    if value is None:
        return None
    text = str(value).translate(_ARABIC_DIGITS).replace(",", "").replace("٬", "").replace("٫", ".").strip()
    if text in {"", "-", "nan", "None"}:
        return None
    try:
        return float(text)
    except ValueError:
        return None


def parse_gregorian(value) -> date | None:
    """Accept YYYY/MM/DD, YYYY-MM-DD or M/D/YYYY (some 2024 monthly files)."""
    if value is None or str(value).strip() == "":
        return None
    text = str(value).translate(_ARABIC_DIGITS).strip()
    for fmt in ("%Y/%m/%d", "%Y-%m-%d", "%m/%d/%Y"):
        try:
            return datetime.strptime(text, fmt).date()
        except ValueError:
            continue
    return None


def hijri_to_gregorian(value) -> date | None:
    """Umm al-Qura Hijri 'YYYY/MM/DD' -> Gregorian date.

    Needs the optional `hijridate` package (pip install hijridate).
    Use only when a file has no Gregorian date column.
    """
    if value is None or str(value).strip() == "":
        return None
    try:
        from hijridate import Hijri  # optional dependency
    except ImportError as exc:
        raise RuntimeError("pip install hijridate to convert Hijri dates") from exc
    y, m, d = (int(p) for p in str(value).translate(_ARABIC_DIGITS).replace("-", "/").split("/")[:3])
    return Hijri(y, m, d).to_gregorian()


def load_region_mapping(path: Path) -> dict[str, str]:
    """Read region_mapping.csv into {variant: canonical}. Check its real headers in week 3."""
    import csv

    mapping: dict[str, str] = {}
    with open(path, encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        next(reader, None)
        for row in reader:
            if len(row) >= 2:
                mapping[row[0].strip()] = row[1].strip()
    return mapping


def normalise_region(value, mapping: dict[str, str]) -> str | None:
    if value is None:
        return None
    text = str(value).strip()
    return mapping.get(text, text)


def clean_file(src: Path, dest_dir: Path, region_mapping: dict[str, str] | None = None) -> Path:
    """Read one CSV, apply the rules above and write Parquet. Stub for week 3."""
    import pandas as pd

    df = pd.read_csv(src, encoding="utf-8-sig", dtype=str)
    df.columns = [normalise_header(c) for c in df.columns]
    for col in ("price_sar", "area_sqm"):
        if col in df:
            df[col] = df[col].map(parse_number)
    if region_mapping and "region" in df:
        df["region"] = df["region"].map(lambda v: normalise_region(v, region_mapping))
    # TODO (week 3): pick the transaction date column per file and parse it.
    df["source_file"] = src.name
    df["loaded_at"] = pd.Timestamp.now(tz="UTC")

    dest_dir.mkdir(parents=True, exist_ok=True)
    out = dest_dir / (src.stem + ".parquet")
    df.to_parquet(out, index=False)
    return out
