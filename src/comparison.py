
import numpy as np
import pandas as pd

from scipy import stats


def prepare_paired_estimates(
    fit_results: pd.DataFrame,
) -> pd.DataFrame:
    """Prepare matched asymptotic current estimates."""

    valid = fit_results[
        fit_results["fit_status"] == "success"
    ]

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

    if not np.isfinite(paired.to_numpy()).all():
        raise ValueError("Non-finite parameter estimates")

    if len(paired) < 3:
        raise ValueError(
            "At least three complete pairs are required"
        )

    paired["difference_ka"] = (
        paired["LAB-B"] - paired["LAB-A"]
    )

    paired["mean_current_ka"] = (
        paired[["LAB-A", "LAB-B"]].mean(axis=1)
    )

    return paired.reset_index()


def compare_laboratories(
    paired: pd.DataFrame,
    confidence_level: float = 0.95,
) -> dict:
    """Perform paired statistical comparison."""

    if not 0 < confidence_level < 1:
        raise ValueError("Invalid confidence level")

    differences = paired["difference_ka"].to_numpy(
        dtype=float
    )

    n = len(differences)

    if n < 3:
        raise ValueError(
            "At least three complete pairs are required"
        )

    if not np.isfinite(differences).all():
        raise ValueError("Invalid paired differences")

    mean_difference = np.mean(differences)
    median_difference = np.median(differences)

    sd = np.std(differences, ddof=1)

    if sd == 0:
        raise ValueError(
            "Inference undefined for constant differences"
        )

    standard_error = sd / np.sqrt(n)

    critical_value = stats.t.ppf(
        (1 + confidence_level) / 2,
        df=n - 1,
    )

    ci_lower = (
        mean_difference
        - critical_value * standard_error
    )

    ci_upper = (
        mean_difference
        + critical_value * standard_error
    )

    t_test = stats.ttest_1samp(
        differences,
        popmean=0,
    )

    wilcoxon_test = stats.wilcoxon(
        differences,
        alternative="two-sided",
    )

    shapiro_test = stats.shapiro(differences)

    effect_size = mean_difference / sd

    return {
        "n_pairs": n,
        "mean_difference_ka": mean_difference,
        "median_difference_ka": median_difference,
        "std_difference_ka": sd,
        "standard_error_ka": standard_error,
        "ci_lower_ka": ci_lower,
        "ci_upper_ka": ci_upper,
        "confidence_level": confidence_level,
        "t_statistic": t_test.statistic,
        "t_pvalue": t_test.pvalue,
        "wilcoxon_statistic": wilcoxon_test.statistic,
        "wilcoxon_pvalue": wilcoxon_test.pvalue,
        "shapiro_statistic": shapiro_test.statistic,
        "shapiro_pvalue": shapiro_test.pvalue,
        "cohens_dz": effect_size,
        "loa_lower_ka": mean_difference - 1.96 * sd,
        "loa_upper_ka": mean_difference + 1.96 * sd,
    }
