
from datetime import date
from typing import Any


LAB_A_MAPPING = {
    "lab_id": "lab_id",
    "magnet_id": "magnet_id",
    "magnet_type": "magnet_type",
    "campaign_id": "campaign_id",
    "test_date": "test_date",
    "quench_number": "quench_number",
    "current_A": "quench_current_a",
    "temperature_K": "temperature_k",
}

LAB_B_MAPPING = {
    "laboratory": "lab_id",
    "magnet": "magnet_id",
    "type": "magnet_type",
    "campaign": "campaign_id",
    "date": "test_date",
    "event": "quench_number",
    "current_kA": "quench_current_a",
    "temperature_K": "temperature_k",
}


def parse_float(value: Any) -> float | None:
    """Convert a measurement into a floating-point value."""

    if value is None or value == "":
        return None

    if isinstance(value, bool):
        raise ValueError("Boolean is not a valid measurement")

    return float(value)


def parse_integer(value: Any) -> int | None:
    """Convert an integer field without silently truncating it."""

    if value is None or value == "":
        return None

    if isinstance(value, bool):
        raise ValueError("Boolean is not a valid integer")

    if isinstance(value, float) and not value.is_integer():
        raise ValueError("Expected an integer value")

    return int(value)


def parse_date(value: Any) -> date | None:
    """Convert an ISO-formatted date into a date object."""

    if value is None or value == "":
        return None

    return date.fromisoformat(str(value))


def transform_record(record: dict[str, Any]) -> dict[str, Any]:
    """Transform a laboratory record into the unified schema."""

    raw = record["raw_payload"]
    source_file = record["source_file"]

    if source_file == "lab_a.csv":
        mapping = LAB_A_MAPPING
        current_factor = 1.0

    elif source_file == "lab_b.json":
        mapping = LAB_B_MAPPING
        current_factor = 1000.0

    else:
        raise ValueError(f"Unknown laboratory source: {source_file}")

    normalised = {
        target: raw.get(source)
        for source, target in mapping.items()
    }

    normalised["test_date"] = parse_date(
        normalised["test_date"]
    )

    normalised["quench_number"] = parse_integer(
        normalised["quench_number"]
    )

    current = parse_float(
        normalised["quench_current_a"]
    )

    normalised["quench_current_a"] = (
        round(current * current_factor, 2)
        if current is not None
        else None
    )

    normalised["temperature_k"] = parse_float(
        normalised["temperature_k"]
    )

    return {
        **record,
        "normalised_data": normalised,
    }
