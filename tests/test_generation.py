
import numpy as np
import pandas as pd

from data.generate import (
    training_curve,
    generate_dataset,
)
from data.corrupt import inject_quality_issues


def test_training_curve_shape():
    rng = np.random.default_rng(42)

    currents = training_curve(
        quench_numbers=np.arange(1, 21),
        asymptotic_current=12000,
        amplitude=3500,
        tau=5,
        noise_std=150,
        rng=rng,
    )

    assert currents.shape == (20,)
    assert np.isfinite(currents).all()


def test_training_curve_without_noise():
    rng = np.random.default_rng(42)

    currents = training_curve(
        quench_numbers=np.arange(1, 21),
        asymptotic_current=12000,
        amplitude=3500,
        tau=5,
        noise_std=0,
        rng=rng,
    )

    assert np.all(np.diff(currents) > 0)
    assert np.all(currents < 12000)


def test_dataset_reproducibility():
    first = generate_dataset(seed=42)
    second = generate_dataset(seed=42)

    pd.testing.assert_frame_equal(first, second)


def test_different_seeds():
    first = generate_dataset(seed=42)
    second = generate_dataset(seed=43)

    assert not first.equals(second)


def test_dataset_dimensions():
    dataset = generate_dataset()

    assert dataset.shape == (800, 8)
    assert dataset["magnet_id"].nunique() == 20
    assert dataset["campaign_id"].nunique() == 40


def test_laboratory_distribution():
    dataset = generate_dataset()

    counts = dataset.groupby("lab_id").size().to_dict()

    assert counts == {
        "LAB-A": 400,
        "LAB-B": 400,
    }


def test_events_per_campaign():
    dataset = generate_dataset()

    counts = dataset.groupby("campaign_id").size()

    assert (counts == 20).all()


def test_unique_experimental_keys():
    dataset = generate_dataset()

    assert not dataset.duplicated(
        subset=["campaign_id", "quench_number"]
    ).any()


def test_corruption_record_count():
    dataset = generate_dataset()

    lab_data = dataset[
        dataset["lab_id"] == "LAB-A"
    ]

    corrupted = inject_quality_issues(lab_data)

    assert len(corrupted) == 407


def test_expected_quality_issues():
    dataset = generate_dataset()

    lab_data = dataset[
        dataset["lab_id"] == "LAB-A"
    ]

    corrupted = inject_quality_issues(lab_data)

    assert corrupted["current_A"].isna().sum() == 3
    assert (corrupted["current_A"] < 0).sum() == 2

    assert (
        corrupted["test_date"] == "invalid-date"
    ).sum() == 2

    assert corrupted.duplicated().sum() == 5

    assert corrupted.duplicated(
        subset=["campaign_id", "quench_number"]
    ).sum() == 7


def test_corruption_preserves_original_data():
    dataset = generate_dataset()

    original = dataset[
        dataset["lab_id"] == "LAB-A"
    ].copy()

    snapshot = original.copy(deep=True)

    inject_quality_issues(original)

    pd.testing.assert_frame_equal(original, snapshot)


def test_corruption_reproducibility():
    dataset = generate_dataset()

    lab_data = dataset[
        dataset["lab_id"] == "LAB-A"
    ]

    first = inject_quality_issues(lab_data, seed=123)
    second = inject_quality_issues(lab_data, seed=123)

    pd.testing.assert_frame_equal(first, second)
