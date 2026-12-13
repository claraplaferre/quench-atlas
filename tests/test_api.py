
import importlib

import psycopg
import pytest

from fastapi.testclient import TestClient


app_module = importlib.import_module("src.app")


@pytest.fixture
def client():
    with TestClient(app_module.app) as test_client:
        yield test_client


def test_dashboard_available(client):
    response = client.get("/")

    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "QUENCHATLAS" in response.text
    assert "magnet-select" in response.text


@pytest.mark.parametrize(
    "path",
    [
        "/static/css/dashboard.css",
        "/static/js/dashboard.js",
    ],
)
def test_static_files_available(client, path):
    response = client.get(path)

    assert response.status_code == 200
    assert len(response.content) > 0


def test_swagger_documentation(client):
    response = client.get("/docs")

    assert response.status_code == 200


def test_openapi_schema(client):
    response = client.get("/openapi.json")

    assert response.status_code == 200

    paths = response.json()["paths"]

    assert "/api/summary" in paths
    assert "/api/magnets" in paths
    assert "/api/models" in paths
    assert "/api/anomalies" in paths
    assert "/api/comparison" in paths


def test_summary_endpoint(client, monkeypatch):
    expected = {
        "experimental_events": 786,
        "magnets": 20,
        "laboratories": 2,
        "campaigns": 40,
        "expected_events": 800,
        "completeness_pct": 98.25,
        "synthetic_data": True,
    }

    monkeypatch.setattr(
        app_module,
        "get_dataset_summary",
        lambda: expected,
    )

    response = client.get("/api/summary")

    assert response.status_code == 200
    assert response.json() == expected


def test_magnet_inventory(client, monkeypatch):
    expected = [
        {
            "magnet_id": "MAG-001",
            "magnet_type": "Dipole",
            "campaigns": 2,
            "observations": 40,
        }
    ]

    monkeypatch.setattr(
        app_module,
        "get_magnets",
        lambda: expected,
    )

    response = client.get("/api/magnets")

    assert response.status_code == 200
    assert response.json() == expected


def test_magnet_details(client, monkeypatch):
    expected = {
        "magnet_id": "MAG-001",
        "observations": [],
        "models": [],
    }

    monkeypatch.setattr(
        app_module,
        "get_magnet_details",
        lambda magnet_id: expected,
    )

    response = client.get("/api/magnets/MAG-001")

    assert response.status_code == 200
    assert response.json() == expected


def test_magnet_not_found(client, monkeypatch):
    monkeypatch.setattr(
        app_module,
        "get_magnet_details",
        lambda magnet_id: None,
    )

    response = client.get("/api/magnets/MAG-999")

    assert response.status_code == 404
    assert response.json() == {
        "detail": "Magnet not found"
    }


def test_models_endpoint(client, monkeypatch):
    expected = [
        {
            "campaign_id": "CMP-A-001",
            "fit_status": "success",
        }
    ]

    monkeypatch.setattr(
        app_module,
        "get_model_results",
        lambda: expected,
    )

    response = client.get("/api/models")

    assert response.status_code == 200
    assert response.json() == expected


def test_anomalies_endpoint(client, monkeypatch):
    expected = [
        {
            "magnet_id": "MAG-007",
            "is_anomaly": True,
        }
    ]

    monkeypatch.setattr(
        app_module,
        "get_anomaly_results",
        lambda: expected,
    )

    response = client.get("/api/anomalies")

    assert response.status_code == 200
    assert response.json() == expected


def test_comparison_endpoint(client, monkeypatch):
    expected = {
        "summary": {
            "n_pairs": 20,
            "mean_difference_ka": -0.1,
        },
        "paired_estimates": [],
    }

    monkeypatch.setattr(
        app_module,
        "get_comparison_results",
        lambda: expected,
    )

    response = client.get("/api/comparison")

    assert response.status_code == 200
    assert response.json() == expected


@pytest.mark.parametrize(
    "endpoint, service",
    [
        (
            "/api/anomalies",
            "get_anomaly_results",
        ),
        (
            "/api/comparison",
            "get_comparison_results",
        ),
    ],
)
def test_insufficient_analytical_data(
    client,
    monkeypatch,
    endpoint,
    service,
):
    def raise_error():
        raise ValueError("Insufficient data")

    monkeypatch.setattr(
        app_module,
        service,
        raise_error,
    )

    response = client.get(endpoint)

    assert response.status_code == 422


def test_database_unavailable(client, monkeypatch):
    def raise_database_error():
        raise psycopg.OperationalError(
            "Simulated database failure"
        )

    monkeypatch.setattr(
        app_module,
        "get_connection",
        raise_database_error,
    )

    response = client.get("/api/health")

    assert response.status_code == 503
    assert response.json() == {
        "detail": "Database service unavailable"
    }


def test_write_operation_not_allowed(client):
    response = client.post("/api/magnets")

    assert response.status_code == 405
