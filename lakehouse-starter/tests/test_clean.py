from datetime import date

import pytest

from saudi_re.clean import normalise_header, normalise_region, parse_gregorian, parse_number


@pytest.mark.parametrize(
    "raw, expected",
    [
        ("\ufeffالمنطقة", "region"),
        ("السعر", "price_sar"),
        (" المساحة ", "area_sqm"),
        ("Some Header", "some_header"),
    ],
)
def test_normalise_header(raw, expected):
    assert normalise_header(raw) == expected


@pytest.mark.parametrize(
    "raw, expected",
    [
        ("1,800,000", 1800000.0),
        ("١٬٢٣٤", 1234.0),
        ("٣٥٠٫٥", 350.5),
        ("", None),
        (None, None),
        ("n/a", None),
    ],
)
def test_parse_number(raw, expected):
    assert parse_number(raw) == expected


@pytest.mark.parametrize(
    "raw, expected",
    [
        ("2024/03/15", date(2024, 3, 15)),
        ("2024-03-15", date(2024, 3, 15)),
        ("3/15/2024", date(2024, 3, 15)),
        ("", None),
        ("not a date", None),
    ],
)
def test_parse_gregorian(raw, expected):
    assert parse_gregorian(raw) == expected


def test_normalise_region_uses_mapping_and_keeps_unknown():
    mapping = {"الرياض": "منطقة الرياض"}
    assert normalise_region(" الرياض ", mapping) == "منطقة الرياض"
    assert normalise_region("مكة المكرمة", {}) == "مكة المكرمة"
