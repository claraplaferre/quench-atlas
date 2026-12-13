
import numpy as np
import pandas as pd


def modified_z_scores(values) -> np.ndarray:
    """Calculate robust modified Z-scores using the MAD."""

    x = np.asarray(values, dtype=float)

    if x.ndim != 1:
        raise ValueError("Input must be one-dimensional")

    if len(x) < 3:
        raise ValueError("At least three observations required")

    if not np.isfinite(x).all():
        raise ValueError("Input contains non-finite values")

    median = np.median(x)

    mad = np.median(
        np.abs(x - median)
    )

    if mad == 0:
        raise ValueError(
            "Modified Z-scores undefined when MAD is zero"
        )

    return 0.67448975 * (x - median) / mad


def detect_magnet_anomalies(
    fit_results: pd.DataFrame,
    threshold: float = 3.5,
) -> pd.DataFrame:
    """Detect atypical magnets using paired laboratory
    estimates of asymptotic current.
    """

    if not np.isfinite(threshold) or threshold <= 0:
        raise ValueError(
            "Threshold must be positive and finite"
        )

    valid = fit_results[
        fit_results["fit_status"] == "success"
    ].copy()

    paired = valid.pivot(
        index="magnet_id",
        columns="lab_id",
        values="asymptotic_current_ka",
    )

    if not {"LAB-A", "LAB-B"}.issubset(paired.columns):
        raise ValueError(
            "Both laboratory datasets are required"
        )

    paired = paired[["LAB-A", "LAB-B"]].dropna()

    paired["mean_asymptotic_current_ka"] = (
        paired[["LAB-A", "LAB-B"]].mean(axis=1)
    )

    paired["modified_z_score"] = modified_z_scores(
        paired["mean_asymptotic_current_ka"]
    )

    paired["is_anomaly"] = (
        paired["modified_z_score"].abs()
        > threshold
    )

    paired["anomaly_direction"] = np.select(
        [
            paired["modified_z_score"] < -threshold,
            paired["modified_z_score"] > threshold,
        ],
        [
            "low",
            "high",
        ],
        default="none",
    )

    return (
        paired.reset_index()
        .sort_values("modified_z_score")
        .reset_index(drop=True)
    )
