
import math
from datetime import date
from typing import Any


REQUIRED_FIELDS = {
    "lab_id": 30,
    "magnet_id": 30,
    "magnet_type": 50,
    "campaign_id": 30,
}

SOURCE_LABORATORIES = {
    "lab_a.csv": "LAB-A",
    "lab_b.json": "LAB-B",
}


def is_positive_finite(value: Any) -> bool:
    """Check whether a measurement is positive and finite."""

    if isinstance(value, bool):
        return False

    if not isinstance(value, (int, float)):
        return False

    return math.isfinite(value) and value > 0


def validate_record(record: dict[str, Any]) -> list[str]:
    """Return all validation errors found in a normalised record."""

    data = record["normalised_data"]
    errors = []

    for field, max_length in REQUIRED_FIELDS.items():
        value = data.get(field)

        if not isinstance(value, str) or not value.strip():
            errors.append(f"{field}: required text field")

        elif len(value) > max_length:
            errors.append(
                f"{field}: exceeds {max_length} characters"
            )

    expected_lab = SOURCE_LABORATORIES.get(
        record["source_file"]
    )

    if expected_lab is None:
        errors.append("Unknown laboratory source")

    elif data.get("lab_id") != expected_lab:
        errors.append("lab_id: inconsistent with source file")

    if not isinstance(data.get("test_date"), date):
        errors.append("test_date: valid date required")

    quench_number = data.get("quench_number")

    if (
        type(quench_number) is not int
        or quench_number <= 0
        or quench_number > 2147483647
    ):
        errors.append("quench_number: positive SQL integer required")

    for field in ("quench_current_a", "temperature_k"):
        if not is_positive_finite(data.get(field)):
            errors.append(
                f"{field}: positive finite measurement required"
            )

    return errors
