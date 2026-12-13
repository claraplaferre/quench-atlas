
import numpy as np
import pandas as pd
import pytest

from src.comparison import (
    prepare_paired_estimates,
    compare_laboratories,
)


@pytest.fixture
def campaign_estimates():
    rows = []

    for i, current in enumerate(
        [11.0, 12.0, 13.0, 12.5, 11.5]
    ):
        for lab_id, offset in [
            ("LAB-A", 0),
            ("LAB-B", -0.1),
        ]:
            rows.append({
                "magnet_id": f"MAG-{i:03d}",
                "lab_id": lab_id,
                "fit_status": "success",
                "asymptotic_current_ka": (
                    current + offset
                ),
            })

    return pd.DataFrame(rows)


@pytest.fixture
def paired_data():
    differences = np.array([
        -0.08,
        -0.12,
        -0.10,
        -0.09,
        -0.11,
        -0.13,
        -0.07,
        -0.10,
    ])

    return pd.DataFrame({
        "difference_ka": differences,
    })


def test_complete_pair_count(campaign_estimates):
    paired = prepare_paired_estimates(
        campaign_estimates
    )

    assert len(paired) == 5


def test_difference_direction(campaign_estimates):
    paired = prepare_paired_estimates(
        campaign_estimates
    )

    np.testing.assert_allclose(
        paired["difference_ka"],
        -0.1,
    )


def test_incomplete_pairs(campaign_estimates):
    incomplete = campaign_estimates.iloc[:-1]

    paired = prepare_paired_estimates(incomplete)

    assert len(paired) == 4


def test_mean_difference(paired_data):
    result = compare_laboratories(paired_data)

    assert result["mean_difference_ka"] == (
        pytest.approx(-0.1)
    )


def test_confidence_interval(paired_data):
    result = compare_laboratories(paired_data)

    assert (
        result["ci_lower_ka"]
        < result["mean_difference_ka"]
        < result["ci_upper_ka"]
    )


def test_significant_difference(paired_data):
    result = compare_laboratories(paired_data)

    assert result["t_pvalue"] < 0.05


def test_effect_size(paired_data):
    result = compare_laboratories(paired_data)

    expected = (
        paired_data["difference_ka"].mean()
        / paired_data["difference_ka"].std()
    )

    assert result["cohens_dz"] == (
        pytest.approx(expected)
    )


def test_agreement_limits(paired_data):
    result = compare_laboratories(paired_data)

    assert (
        result["loa_lower_ka"]
        < result["mean_difference_ka"]
        < result["loa_upper_ka"]
    )


def test_constant_differences():
    paired = pd.DataFrame({
        "difference_ka": [1.0, 1.0, 1.0],
    })

    with pytest.raises(ValueError):
        compare_laboratories(paired)


def test_invalid_confidence_level(paired_data):
    with pytest.raises(ValueError):
        compare_laboratories(
            paired_data,
            confidence_level=1.5,
        )
