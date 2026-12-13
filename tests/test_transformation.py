
from datetime import date

import pytest

from src.transformation import (
    parse_float,
    parse_integer,
    parse_date,
    transform_record,
)


@pytest.mark.parametrize(
    "value, expected",
    [
        ("8400.25", 8400.25),
        (8400, 8400.0),
        (None, None),
        ("", None),
    ],
)
def test_parse_float(value, expected):
    assert parse_float(value) == expected


@pytest.mark.parametrize(
    "value",
    [True, "invalid"],
)
def test_invalid_float(value):
    with pytest.raises(ValueError):
        parse_float(value)


@pytest.mark.parametrize(
    "value, expected",
    [
        ("3", 3),
        (3, 3),
        (3.0, 3),
        (None, None),
    ],
)
def test_parse_integer(value, expected):
    assert parse_integer(value) == expected


@pytest.mark.parametrize(
    "value",
    [True, 3.5, "invalid"],
)
def test_invalid_integer(value):
    with pytest.raises(ValueError):
        parse_integer(value)


def test_parse_valid_date():
    assert parse_date("2026-10-12") == date(2026, 10, 12)


def test_parse_invalid_date():
    with pytest.raises(ValueError):
        parse_date("invalid-date")


def test_transform_lab_a():
    record = {
        "source_file": "lab_a.csv",
        "source_row": 1,
        "raw_payload": {
            "lab_id": "LAB-A",
            "magnet_id": "MAG-001",
            "magnet_type": "Dipole",
            "campaign_id": "CMP-A-001",
            "test_date": "2026-10-12",
            "quench_number": "1",
            "current_A": "8400",
            "temperature_K": "1.9",
        },
    }

    result = transform_record(record)
    data = result["normalised_data"]

    assert data["quench_current_a"] == 8400.0
    assert data["quench_number"] == 1
    assert data["temperature_k"] == 1.9
    assert data["test_date"] == date(2026, 10, 12)
    assert result["raw_payload"] == record["raw_payload"]


def test_transform_lab_b():
    record = {
        "source_file": "lab_b.json",
        "source_row": 1,
        "raw_payload": {
            "laboratory": "LAB-B",
            "magnet": "MAG-001",
            "type": "Dipole",
            "campaign": "CMP-B-001",
            "date": "2026-10-19",
            "event": 1,
            "current_kA": 8.4,
            "temperature_K": 1.9,
        },
    }

    result = transform_record(record)
    data = result["normalised_data"]

    assert data["lab_id"] == "LAB-B"
    assert data["magnet_id"] == "MAG-001"
    assert data["quench_current_a"] == 8400.0
    assert data["quench_number"] == 1


def test_unknown_laboratory():
    record = {
        "source_file": "unknown.csv",
        "source_row": 1,
        "raw_payload": {},
    }

    with pytest.raises(ValueError, match="Unknown laboratory"):
        transform_record(record)
