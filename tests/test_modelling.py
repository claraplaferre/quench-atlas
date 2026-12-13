
import numpy as np
import pandas as pd
import pytest

from src.modelling import (
    training_model,
    fit_training_curve,
    fit_all_campaigns,
)


def test_model_parameter_recovery():
    x = np.arange(1, 21)

    expected = [12.0, 4.0, 5.0]

    y = training_model(x, *expected)

    result = fit_training_curve(x, y)

    np.testing.assert_allclose(
        result["parameters"],
        expected,
        rtol=1e-4,
    )

    assert result["rmse"] < 1e-6
    assert result["r_squared"] == pytest.approx(1.0)


def test_model_monotonicity():
    x = np.arange(1, 21)

    y = training_model(x, 12.0, 4.0, 5.0)

    assert np.all(np.diff(y) > 0)


def test_model_asymptotic_behaviour():
    result = training_model(
        np.array([1000]),
        12.0,
        4.0,
        5.0,
    )

    assert result[0] == pytest.approx(12.0)


def test_insufficient_observations():
    with pytest.raises(ValueError):
        fit_training_curve(
            [1, 2, 3],
            [8.0, 9.0, 10.0],
        )


def test_mismatched_input_lengths():
    with pytest.raises(ValueError):
        fit_training_curve(
            np.arange(1, 21),
            np.arange(1, 10),
        )


def test_non_finite_measurements():
    x = np.arange(1, 21)

    y = training_model(x, 12.0, 4.0, 5.0)
    y[0] = np.nan

    with pytest.raises(ValueError):
        fit_training_curve(x, y)


def test_duplicate_quench_numbers():
    x = np.arange(1, 21)
    x[-1] = x[-2]

    y = training_model(x, 12.0, 4.0, 5.0)

    with pytest.raises(ValueError):
        fit_training_curve(x, y)


def test_confidence_interval_dimensions():
    x = np.arange(1, 21)

    rng = np.random.default_rng(42)

    y = (
        training_model(x, 12.0, 4.0, 5.0)
        + rng.normal(0, 0.1, size=len(x))
    )

    result = fit_training_curve(x, y)

    intervals = result["confidence_intervals"]

    assert intervals.shape == (3, 2)
    assert np.isfinite(intervals).all()

    assert np.all(
        intervals[:, 0] <= result["parameters"]
    )

    assert np.all(
        intervals[:, 1] >= result["parameters"]
    )


def test_multi_campaign_failure_handling():
    x = np.arange(1, 21)

    rng = np.random.default_rng(42)

    y = (
        training_model(x, 12.0, 4.0, 5.0)
        + rng.normal(0, 0.1, size=len(x))
    )

    valid = pd.DataFrame({
        "campaign_id": "CMP-A-001",
        "magnet_id": "MAG-001",
        "lab_id": "LAB-A",
        "quench_number": x,
        "quench_current_a": y * 1000,
    })

    invalid = valid.head(3).copy()
    invalid["campaign_id"] = "CMP-B-001"
    invalid["lab_id"] = "LAB-B"

    dataset = pd.concat(
        [valid, invalid],
        ignore_index=True,
    )

    results = fit_all_campaigns(dataset)

    assert len(results) == 2

    statuses = results.set_index(
        "campaign_id"
    )["fit_status"]

    assert statuses["CMP-A-001"] == "success"
    assert statuses["CMP-B-001"] == "failed"
