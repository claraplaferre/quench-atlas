
import csv
import json
from pathlib import Path
from typing import Any


def extract_csv(file_path: Path) -> list[dict[str, Any]]:
    """Extract CSV records while preserving their provenance."""

    records = []

    with file_path.open("r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)

        for row_number, row in enumerate(reader, start=1):
            records.append({
                "source_file": file_path.name,
                "source_row": row_number,
                "raw_payload": dict(row),
            })

    return records


def extract_json(file_path: Path) -> list[dict[str, Any]]:
    """Extract JSON records while preserving their provenance."""

    with file_path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, list):
        raise ValueError("Expected a JSON array of records")

    records = []

    for row_number, row in enumerate(data, start=1):
        if not isinstance(row, dict):
            raise ValueError(
                f"Expected an object at record {row_number}"
            )

        records.append({
            "source_file": file_path.name,
            "source_row": row_number,
            "raw_payload": row,
        })

    return records


def extract_file(file_path: Path) -> list[dict[str, Any]]:
    """Select the appropriate extractor for the file format."""

    suffix = file_path.suffix.lower()

    if suffix == ".csv":
        return extract_csv(file_path)

    if suffix == ".json":
        return extract_json(file_path)

    raise ValueError(f"Unsupported file format: {suffix}")
