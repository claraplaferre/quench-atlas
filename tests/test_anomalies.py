
import numpy as np
import pandas as pd
import pytest

from src.anomalies import (
    modified_z_scores,
    detect_magnet_anomalies,
)


def test_median_score_is_zero():
    scores = modified_z_scores(
        [1, 2, 3, 4, 5]
    )

    assert scores[2] == pytest.approx(0)


def test_extreme_observation_detected():
    scores = modified_z_scores(
        [11, 11.5, 12, 12.5, 13, 3]
    )

    assert scores[-1] < -3.5


def test_translation_invariance():
    values = np.array([1, 2, 3, 4, 10])

    np.testing.assert_allclose(
        modified_z_scores(values),
        modified_z_scores(values + 100),
    )


def test_scale_invariance():
    values = np.array([1, 2, 3, 4, 10])

    np.testing.assert_allclose(
        modified_z_scores(values),
        modified_z_scores(values * 1000),
    )


def test_zero_mad():
    with pytest.raises(ValueError):
        modified_z_scores([5, 5, 5, 5])


def test_non_finite_values():
    with pytest.raises(ValueError):
        modified_z_scores([1, 2, np.nan])


def test_insufficient_observations():
    with pytest.raises(ValueError):
        modified_z_scores([1, 2])


@pytest.fixture
def campaign_estimates():
    rows = []

    currents = [
        11.0, 11.5, 12.0, 12.5,
        13.0, 12.2, 7.0,
    ]

    for i, current in enumerate(currents):

        for lab_id in ["LAB-A", "LAB-B"]:

            rows.append({
                "magnet_id": f"MAG-{i:03d}",
                "lab_id": lab_id,
                "asymptotic_current_ka": current,
                "fit_status": "success",
            })

    return pd.DataFrame(rows)


def test_magnet_level_detection(campaign_estimates):
    results = detect_magnet_anomalies(
        campaign_estimates
    )

    assert len(results) == 7

    detected = set(
        results.loc[
            results["is_anomaly"],
            "magnet_id",
        ]
    )

    assert detected == {"MAG-006"}


def test_incomplete_pairs_excluded(campaign_estimates):
    incomplete = campaign_estimates[
        ~(
            (campaign_estimates["magnet_id"] == "MAG-000")
            & (campaign_estimates["lab_id"] == "LAB-B")
        )
    ]

    results = detect_magnet_anomalies(incomplete)

    assert len(results) == 6
    assert "MAG-000" not in set(results["magnet_id"])


def test_invalid_threshold(campaign_estimates):
    with pytest.raises(ValueError):
        detect_magnet_anomalies(
            campaign_estimates,
            threshold=-1,
        )
