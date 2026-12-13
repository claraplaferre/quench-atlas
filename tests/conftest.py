
import os

import pytest

from src.database import get_connection


def pytest_addoption(parser):
    parser.addoption(
        "--run-integration",
        action="store_true",
        default=False,
        help="Run PostgreSQL integration tests",
    )


def pytest_collection_modifyitems(config, items):
    if config.getoption("--run-integration"):
        return

    skip_integration = pytest.mark.skip(
        reason="Requires --run-integration"
    )

    for item in items:
        if "integration" in item.keywords:
            item.add_marker(skip_integration)


def reset_test_database():
    """Clean only the dedicated testing database."""

    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("SELECT current_database()")

            database_name = cursor.fetchone()[0]

            if database_name != "quench_atlas_test":
                raise RuntimeError(
                    "Refusing to reset a non-test database"
                )

            cursor.execute(
                """
                TRUNCATE TABLE
                    ingestion_records,
                    quench_events,
                    test_campaigns,
                    magnets,
                    laboratories
                RESTART IDENTITY
                """
            )


@pytest.fixture
def test_database(monkeypatch):
    """Provide an isolated database for integration tests."""

    monkeypatch.setenv(
        "POSTGRES_DB",
        "quench_atlas_test",
    )

    reset_test_database()

    yield

    reset_test_database()
