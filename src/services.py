
import json

import pandas as pd

from src.analysis import load_quench_data
from src.modelling import fit_all_campaigns
from src.anomalies import detect_magnet_anomalies
from src.comparison import (
    prepare_paired_estimates,
    compare_laboratories,
)


def dataframe_to_records(
    dataframe: pd.DataFrame,
) -> list[dict]:
    """Convert analytical results into JSON-compatible records."""

    return json.loads(
        dataframe.to_json(
            orient="records",
            date_format="iso",
            double_precision=12,
        )
    )


def get_dataset_summary() -> dict:
    """Return descriptive information about the dataset."""

    df = load_quench_data()

    return {
        "experimental_events": len(df),
        "magnets": int(df["magnet_id"].nunique()),
        "laboratories": int(df["lab_id"].nunique()),
        "campaigns": int(df["campaign_id"].nunique()),
        "expected_events": 800,
        "completeness_pct": len(df) / 800 * 100,
        "synthetic_data": True,
    }


def get_magnets() -> list[dict]:
    """Return available magnets and campaign counts."""

    df = load_quench_data()

    magnets = (
        df.groupby(
            ["magnet_id", "magnet_type"],
            as_index=False,
        )
        .agg(
            campaigns=("campaign_id", "nunique"),
            observations=("quench_number", "count"),
        )
        .sort_values("magnet_id")
    )

    return dataframe_to_records(magnets)


def get_magnet_details(magnet_id: str) -> dict | None:
    """Retrieve experimental measurements and model results."""

    df = load_quench_data()

    selected = df[
        df["magnet_id"] == magnet_id
    ].copy()

    if selected.empty:
        return None

    fits = fit_all_campaigns(selected)

    return {
        "magnet_id": magnet_id,
        "magnet_type": selected["magnet_type"].iloc[0],
        "observations": dataframe_to_records(selected),
        "models": dataframe_to_records(fits),
    }


def get_model_results() -> list[dict]:
    """Return statistical model estimates."""

    df = load_quench_data()

    fits = fit_all_campaigns(df)

    return dataframe_to_records(fits)


def get_anomaly_results() -> list[dict]:
    """Return magnet-level anomaly detection results."""

    df = load_quench_data()

    fits = fit_all_campaigns(df)

    anomalies = detect_magnet_anomalies(fits)

    return dataframe_to_records(anomalies)


def get_comparison_results() -> dict:
    """Return paired statistical comparison results."""

    df = load_quench_data()

    fits = fit_all_campaigns(df)

    paired = prepare_paired_estimates(fits)

    comparison = compare_laboratories(paired)

    summary = dataframe_to_records(
        pd.DataFrame([comparison])
    )[0]

    return {
        "summary": summary,
        "paired_estimates": dataframe_to_records(paired),
    }
