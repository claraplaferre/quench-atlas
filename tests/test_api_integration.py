
import pytest

from fastapi.testclient import TestClient

from src.app import app
from src.pipeline import run_pipeline


pytestmark = pytest.mark.integration


@pytest.fixture
def populated_client(test_database):
    run_pipeline()

    with TestClient(app) as client:
        yield client


def test_health_integration(populated_client):
    response = populated_client.get("/api/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_summary_integration(populated_client):
    response = populated_client.get("/api/summary")

    assert response.status_code == 200

    data = response.json()

    assert data["experimental_events"] == 786
    assert data["magnets"] == 20
    assert data["campaigns"] == 40
    assert data["completeness_pct"] == pytest.approx(
        98.25
    )


def test_magnets_integration(populated_client):
    response = populated_client.get("/api/magnets")

    assert response.status_code == 200
    assert len(response.json()) == 20


def test_magnet_details_integration(populated_client):
    response = populated_client.get(
        "/api/magnets/MAG-001"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["magnet_id"] == "MAG-001"
    assert 0 < len(data["observations"]) <= 40
    assert len(data["models"]) == 2

    assert {
        row["lab_id"]
        for row in data["observations"]
    } == {"LAB-A", "LAB-B"}


def test_models_integration(populated_client):
    response = populated_client.get("/api/models")

    assert response.status_code == 200

    results = response.json()

    assert len(results) == 40

    assert all(
        row["fit_status"] in {
            "success",
            "warning",
            "failed",
        }
        for row in results
    )


def test_anomalies_integration(populated_client):
    response = populated_client.get("/api/anomalies")

    assert response.status_code == 200

    results = response.json()

    assert 3 <= len(results) <= 20

    for row in results:
        assert row["is_anomaly"] == (
            abs(row["modified_z_score"]) > 3.5
        )


def test_comparison_integration(populated_client):
    response = populated_client.get(
        "/api/comparison"
    )

    assert response.status_code == 200

    data = response.json()
    summary = data["summary"]

    assert summary["n_pairs"] == len(
        data["paired_estimates"]
    )

    assert 3 <= summary["n_pairs"] <= 20

    assert 0 <= summary["t_pvalue"] <= 1

    assert (
        summary["ci_lower_ka"]
        <= summary["mean_difference_ka"]
        <= summary["ci_upper_ka"]
    )


def test_missing_magnet_integration(populated_client):
    response = populated_client.get(
        "/api/magnets/MAG-999"
    )

    assert response.status_code == 404
