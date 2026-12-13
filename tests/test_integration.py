
import psycopg
import pytest

from src.database import get_connection
from src.pipeline import run_pipeline


pytestmark = pytest.mark.integration


def query_scalar(query):
    """Execute a query and return a single value."""

    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(query)
            return cursor.fetchone()[0]


def test_database_connection(test_database):
    assert query_scalar(
        "SELECT current_database()"
    ) == "quench_atlas_test"


def test_full_pipeline(test_database):
    summary = run_pipeline()

    assert summary == {
        "accepted": 786,
        "duplicate": 10,
        "conflict": 4,
        "invalid": 14,
    }


def test_database_contents(test_database):
    run_pipeline()

    assert query_scalar(
        "SELECT COUNT(*) FROM laboratories"
    ) == 2

    assert query_scalar(
        "SELECT COUNT(*) FROM magnets"
    ) == 20

    assert query_scalar(
        "SELECT COUNT(*) FROM test_campaigns"
    ) == 40

    assert query_scalar(
        "SELECT COUNT(*) FROM quench_events"
    ) == 786

    assert query_scalar(
        "SELECT COUNT(*) FROM ingestion_records"
    ) == 814


def test_pipeline_idempotency(test_database):
    run_pipeline()

    second_run = run_pipeline()

    assert second_run == {
        "accepted": 0,
        "duplicate": 796,
        "conflict": 4,
        "invalid": 14,
    }

    assert query_scalar(
        "SELECT COUNT(*) FROM quench_events"
    ) == 786

    assert query_scalar(
        "SELECT COUNT(*) FROM ingestion_records"
    ) == 1628


def test_rejected_record_traceability(test_database):
    run_pipeline()

    assert query_scalar(
        """
        SELECT COUNT(*)
        FROM ingestion_records
        WHERE validation_status = 'rejected'
          AND error_details IS NOT NULL
          AND raw_payload IS NOT NULL
        """
    ) == 18


def test_duplicate_constraint(test_database):
    run_pipeline()

    with get_connection() as conn:
        with pytest.raises(psycopg.errors.UniqueViolation):
            with conn.transaction():
                with conn.cursor() as cursor:
                    cursor.execute(
                        """
                        INSERT INTO quench_events (
                            campaign_id,
                            quench_number,
                            quench_current_a,
                            temperature_k
                        )
                        SELECT
                            campaign_id,
                            quench_number,
                            quench_current_a,
                            temperature_k
                        FROM quench_events
                        LIMIT 1
                        """
                    )


def test_transaction_rollback(test_database):
    with pytest.raises(RuntimeError):
        with get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    INSERT INTO laboratories (lab_id, name)
                    VALUES (%s, %s)
                    """,
                    ("LAB-TEST", "Temporary laboratory"),
                )

            raise RuntimeError("Simulated failure")

    assert query_scalar(
        "SELECT COUNT(*) FROM laboratories"
    ) == 0


def test_scientific_anomalies_preserved(test_database):
    run_pipeline()

    assert query_scalar(
        """
        SELECT COUNT(DISTINCT c.magnet_id)
        FROM quench_events AS q
        JOIN test_campaigns AS c
            ON q.campaign_id = c.campaign_id
        WHERE c.magnet_id IN ('MAG-007', 'MAG-014')
        """
    ) == 2
