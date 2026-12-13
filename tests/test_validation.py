
from datetime import date

import pytest

from src.validation import (
    is_positive_finite,
    validate_record,
)


@pytest.fixture
def valid_record():
    """Provide an independent valid record for each test."""

    return {
        "source_file": "lab_a.csv",
        "source_row": 1,
        "normalised_data": {
            "lab_id": "LAB-A",
            "magnet_id": "MAG-001",
            "magnet_type": "Dipole",
            "campaign_id": "CMP-A-001",
            "test_date": date(2026, 10, 12),
            "quench_number": 1,
            "quench_current_a": 8400.0,
            "temperature_k": 1.9,
        },
    }


@pytest.mark.parametrize(
    "value",
    [1, 8400.0, 1.9],
)
def test_positive_finite_values(value):
    assert is_positive_finite(value)


@pytest.mark.parametrize(
    "value",
    [
        0,
        -500,
        None,
        float("nan"),
        float("inf"),
        float("-inf"),
        True,
        "8400",
    ],
)
def test_invalid_measurements(value):
    assert not is_positive_finite(value)


def test_valid_record(valid_record):
    assert validate_record(valid_record) == []


@pytest.mark.parametrize(
    "field, value",
    [
        ("quench_current_a", None),
        ("quench_current_a", -500.0),
        ("temperature_k", 0.0),
        ("temperature_k", float("nan")),
        ("magnet_id", ""),
        ("magnet_id", None),
        ("magnet_id", "X" * 31),
        ("campaign_id", ""),
        ("magnet_type", ""),
        ("test_date", None),
        ("quench_number", 0),
        ("quench_number", -1),
        ("quench_number", 1.5),
        ("quench_number", True),
        ("quench_number", 2147483648),
    ],
)
def test_invalid_record_fields(
    valid_record,
    field,
    value,
):
    valid_record["normalised_data"][field] = value

    errors = validate_record(valid_record)

    assert errors
    assert any(field in error for error in errors)


def test_inconsistent_laboratory(valid_record):
    valid_record["normalised_data"]["lab_id"] = "LAB-B"

    errors = validate_record(valid_record)

    assert "lab_id: inconsistent with source file" in errors


def test_unknown_source(valid_record):
    valid_record["source_file"] = "unknown.csv"

    errors = validate_record(valid_record)

    assert "Unknown laboratory source" in errors


def test_multiple_validation_errors(valid_record):
    data = valid_record["normalised_data"]

    data["quench_current_a"] = -500.0
    data["temperature_k"] = None
    data["magnet_id"] = ""

    errors = validate_record(valid_record)

    assert len(errors) == 3


def test_low_current_remains_valid(valid_record):
    valid_record["normalised_data"][
        "quench_current_a"
    ] = 6000.0

    assert validate_record(valid_record) == []
