
import os
from pathlib import Path
from typing import Any

import psycopg
from dotenv import load_dotenv
from psycopg.types.json import Jsonb


PROJECT_ROOT = Path(__file__).resolve().parents[1]

load_dotenv(PROJECT_ROOT / ".env")


def get_connection() -> psycopg.Connection:
    """Create a connection to the PostgreSQL database."""

    return psycopg.connect(
        host=os.environ["POSTGRES_HOST"],
        port=int(os.environ["POSTGRES_PORT"]),
        dbname=os.environ["POSTGRES_DB"],
        user=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
        connect_timeout=5,
    )


def ensure_metadata(
    cursor: psycopg.Cursor,
    data: dict[str, Any],
) -> None:
    """Insert and verify laboratory, magnet and campaign metadata."""

    cursor.execute(
        """
        INSERT INTO laboratories (lab_id, name)
        VALUES (%s, %s)
        ON CONFLICT (lab_id) DO NOTHING
        """,
        (
            data["lab_id"],
            f"Synthetic Laboratory {data['lab_id'][-1]}",
        ),
    )

    cursor.execute(
        """
        INSERT INTO magnets (magnet_id, magnet_type)
        VALUES (%s, %s)
        ON CONFLICT (magnet_id) DO NOTHING
        """,
        (data["magnet_id"], data["magnet_type"]),
    )

    cursor.execute(
        """
        SELECT magnet_type
        FROM magnets
        WHERE magnet_id = %s
        """,
        (data["magnet_id"],),
    )

    existing_type = cursor.fetchone()[0]

    if existing_type != data["magnet_type"]:
        raise ValueError("Conflicting magnet metadata")

    cursor.execute(
        """
        INSERT INTO test_campaigns (
            campaign_id, lab_id, magnet_id, test_date
        )
        VALUES (%s, %s, %s, %s)
        ON CONFLICT (campaign_id) DO NOTHING
        """,
        (
            data["campaign_id"],
            data["lab_id"],
            data["magnet_id"],
            data["test_date"],
        ),
    )

    cursor.execute(
        """
        SELECT lab_id, magnet_id, test_date
        FROM test_campaigns
        WHERE campaign_id = %s
        """,
        (data["campaign_id"],),
    )

    existing_campaign = cursor.fetchone()

    expected_campaign = (
        data["lab_id"],
        data["magnet_id"],
        data["test_date"],
    )

    if existing_campaign != expected_campaign:
        raise ValueError("Conflicting campaign metadata")


def store_event(
    cursor: psycopg.Cursor,
    data: dict[str, Any],
) -> tuple[int, str, str | None]:
    """Insert a new event or classify an existing event."""

    ensure_metadata(cursor, data)

    cursor.execute(
        """
        INSERT INTO quench_events (
            campaign_id,
            quench_number,
            quench_current_a,
            temperature_k
        )
        VALUES (%s, %s, %s, %s)
        ON CONFLICT (campaign_id, quench_number)
        DO NOTHING
        RETURNING event_id
        """,
        (
            data["campaign_id"],
            data["quench_number"],
            data["quench_current_a"],
            data["temperature_k"],
        ),
    )

    inserted = cursor.fetchone()

    if inserted is not None:
        return inserted[0], "accepted", None

    cursor.execute(
        """
        SELECT event_id, quench_current_a, temperature_k
        FROM quench_events
        WHERE campaign_id = %s
          AND quench_number = %s
        """,
        (
            data["campaign_id"],
            data["quench_number"],
        ),
    )

    event_id, current, temperature = cursor.fetchone()

    if (
        current == data["quench_current_a"]
        and temperature == data["temperature_k"]
    ):
        return event_id, "duplicate", None

    return (
        event_id,
        "rejected",
        "Conflicting measurements for existing event",
    )


def log_ingestion(
    cursor: psycopg.Cursor,
    record: dict[str, Any],
    status: str,
    event_id: int | None = None,
    error_details: str | None = None,
) -> None:
    """Preserve the source record and its ingestion outcome."""

    cursor.execute(
        """
        INSERT INTO ingestion_records (
            event_id,
            source_file,
            source_row,
            raw_payload,
            validation_status,
            error_details
        )
        VALUES (%s, %s, %s, %s, %s, %s)
        """,
        (
            event_id,
            record["source_file"],
            record["source_row"],
            Jsonb(record["raw_payload"]),
            status,
            error_details,
        ),
    )
