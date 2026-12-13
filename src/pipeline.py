
from pathlib import Path
from typing import Any

import psycopg

from src.extraction import extract_file
from src.transformation import transform_record
from src.validation import validate_record
from src.database import (
    get_connection,
    store_event,
    log_ingestion,
)


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data" / "raw"


def process_record(
    conn: psycopg.Connection,
    record: dict[str, Any],
) -> str:
    """Process one record and preserve its ingestion outcome."""

    try:
        transformed = transform_record(record)
        errors = validate_record(transformed)

    except (ValueError, TypeError, OverflowError) as exc:
        errors = [f"Transformation error: {exc}"]

    if errors:
        with conn.cursor() as cursor:
            log_ingestion(
                cursor,
                record,
                status="rejected",
                error_details="; ".join(errors),
            )

        return "invalid"

    try:
        with conn.transaction():
            with conn.cursor() as cursor:
                event_id, status, error = store_event(
                    cursor,
                    transformed["normalised_data"],
                )

                log_ingestion(
                    cursor,
                    record,
                    status=status,
                    event_id=event_id,
                    error_details=error,
                )

    except ValueError as exc:
        with conn.cursor() as cursor:
            log_ingestion(
                cursor,
                record,
                status="rejected",
                error_details=str(exc),
            )

        return "conflict"

    if status == "rejected":
        return "conflict"

    return status


def run_pipeline() -> dict[str, int]:
    """Run the complete laboratory data ingestion pipeline."""

    summary = {
        "accepted": 0,
        "duplicate": 0,
        "conflict": 0,
        "invalid": 0,
    }

    files = [
        DATA_DIR / "lab_a.csv",
        DATA_DIR / "lab_b.json",
    ]

    with get_connection() as conn:
        with conn.transaction():
            for file_path in files:
                records = extract_file(file_path)

                print(
                    f"Processing {file_path.name}: "
                    f"{len(records)} records"
                )

                for record in records:
                    outcome = process_record(conn, record)
                    summary[outcome] += 1

    return summary


def main() -> None:
    print("QuenchAtlas — Scientific Data Ingestion")
    print("-" * 45)

    summary = run_pipeline()

    print("\nIngestion summary")
    print("-" * 45)

    for outcome, count in summary.items():
        print(f"{outcome.capitalize():<15} {count}")

    print("-" * 45)
    print(f"Total processed: {sum(summary.values())}")
    print("Pipeline completed successfully.")


if __name__ == "__main__":
    main()
