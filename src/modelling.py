import warnings

import pandas as pd
from scipy.optimize import OptimizeWarning

import numpy as np
from scipy.optimize import curve_fit
from scipy.stats import t


def training_model(
    n,
    asymptotic_current,
    amplitude,
    tau,
):
    """Evaluate the exponential saturation model."""

    return (
        asymptotic_current
        - amplitude * np.exp(-n / tau)
    )


def fit_training_curve(
    quench_numbers,
    currents_ka,
):
    """Estimate training curve parameters using non-linear
    least squares.
    """

    x = np.asarray(quench_numbers, dtype=float)
    y = np.asarray(currents_ka, dtype=float)

    if x.ndim != 1 or y.ndim != 1:
        raise ValueError("Inputs must be one-dimensional")

    if len(x) != len(y):
        raise ValueError("Input lengths must match")

    if len(x) < 6:
        raise ValueError("At least six observations are required")

    if not np.isfinite(x).all():
        raise ValueError("Invalid quench numbers")

    if not np.isfinite(y).all():
        raise ValueError("Invalid current measurements")

    if np.any(x <= 0) or np.any(y <= 0):
        raise ValueError("Measurements must be positive")

    if len(np.unique(x)) != len(x):
        raise ValueError("Duplicate quench numbers")

    initial_parameters = [
        np.max(y),
        max(np.max(y) - np.min(y), 0.1),
        5.0,
    ]

    parameters, covariance = curve_fit(
        training_model,
        x,
        y,
        p0=initial_parameters,
        bounds=(
            [0.0, 0.0, 0.01],
            [np.inf, np.inf, np.inf],
        ),
        maxfev=10000,
    )

    predictions = training_model(x, *parameters)
    residuals = y - predictions

    ss_res = np.sum(residuals ** 2)
    ss_tot = np.sum((y - np.mean(y)) ** 2)

    rmse = np.sqrt(np.mean(residuals ** 2))
    mae = np.mean(np.abs(residuals))

    r_squared = (
        1 - ss_res / ss_tot
        if ss_tot > 0
        else np.nan
    )

    standard_errors = np.sqrt(
        np.diag(covariance)
    )

    degrees_of_freedom = len(y) - len(parameters)

    critical_value = t.ppf(
        0.975,
        df=degrees_of_freedom,
    )

    confidence_intervals = np.column_stack(
        (
            parameters - critical_value * standard_errors,
            parameters + critical_value * standard_errors,
        )
    )

    return {
        "parameters": parameters,
        "covariance": covariance,
        "standard_errors": standard_errors,
        "confidence_intervals": confidence_intervals,
        "predictions": predictions,
        "residuals": residuals,
        "rmse": rmse,
        "mae": mae,
        "r_squared": r_squared,
        "observations": len(y),
        "degrees_of_freedom": degrees_of_freedom,
    }



def fit_all_campaigns(
    dataset: pd.DataFrame,
) -> pd.DataFrame:
    """Fit the training model independently to each campaign.

    Failed or unreliable fits are recorded rather than
    silently excluded from the analytical results.
    """

    results = []

    grouped = dataset.groupby(
        ["campaign_id", "magnet_id", "lab_id"]
    )

    for keys, group in grouped:
        campaign_id, magnet_id, lab_id = keys

        group = group.sort_values("quench_number")

        x = group["quench_number"].to_numpy()
        y = (
            group["quench_current_a"].to_numpy()
            / 1000
        )

        row = {
            "campaign_id": campaign_id,
            "magnet_id": magnet_id,
            "lab_id": lab_id,
            "observations": len(group),
        }

        try:
            with warnings.catch_warnings(record=True) as caught:
                warnings.simplefilter(
                    "always", OptimizeWarning
                )

                fit = fit_training_curve(x, y)

            parameters = fit["parameters"]
            errors = fit["standard_errors"]
            intervals = fit["confidence_intervals"]

            fit_warnings = [
                str(w.message) for w in caught
            ]

            if not np.isfinite(parameters).all():
                raise ValueError(
                    "Non-finite parameter estimates"
                )

            if not np.isfinite(fit["covariance"]).all():
                fit_warnings.append(
                    "Non-finite covariance matrix"
                )

            if not np.isfinite(intervals).all():
                fit_warnings.append(
                    "Non-finite confidence intervals"
                )

            if np.linalg.matrix_rank(
                fit["covariance"]
            ) < 3 if np.isfinite(
                fit["covariance"]
            ).all() else False:
                fit_warnings.append(
                    "Rank-deficient covariance matrix"
                )

            row.update({
                "asymptotic_current_ka": parameters[0],
                "amplitude_ka": parameters[1],
                "tau": parameters[2],

                "asymptotic_current_se": errors[0],
                "amplitude_se": errors[1],
                "tau_se": errors[2],

                "asymptotic_current_ci_lower": intervals[0, 0],
                "asymptotic_current_ci_upper": intervals[0, 1],

                "amplitude_ci_lower": intervals[1, 0],
                "amplitude_ci_upper": intervals[1, 1],

                "tau_ci_lower": intervals[2, 0],
                "tau_ci_upper": intervals[2, 1],

                "rmse": fit["rmse"],
                "mae": fit["mae"],
                "r_squared": fit["r_squared"],

                "fit_status": (
                    "warning" if fit_warnings else "success"
                ),

                "fit_error": (
                    "; ".join(fit_warnings)
                    if fit_warnings else None
                ),
            })

        except (
            RuntimeError,
            ValueError,
            FloatingPointError,
            np.linalg.LinAlgError,
        ) as exc:
            row.update({
                "fit_status": "failed",
                "fit_error": str(exc),
            })

        results.append(row)

    return pd.DataFrame(results)
