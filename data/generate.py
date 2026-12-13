
from pathlib import Path

import numpy as np
import pandas as pd

from data.corrupt import inject_quality_issues

SEED = 42
N_MAGNETS = 20
N_QUENCHES = 20

OUTPUT_DIR = Path(__file__).resolve().parent / "raw"

LOW_PERFORMANCE_MAGNETS = {"MAG-007", "MAG-014"}

LABORATORIES = {
    "LAB-A": {"current_offset": 0.0, "test_date": "2026-10-12"},
    "LAB-B": {"current_offset": -100.0, "test_date": "2026-10-19"},
}


def training_curve(
    quench_numbers: np.ndarray,
    asymptotic_current: float,
    amplitude: float,
    tau: float,
    noise_std: float,
    rng: np.random.Generator,
) -> np.ndarray:
    """Generate a simplified synthetic magnet training curve."""

    expected_current = (
        asymptotic_current
        - amplitude * np.exp(-quench_numbers / tau)
    )

    noise = rng.normal(
        loc=0.0,
        scale=noise_std,
        size=len(quench_numbers),
    )

    return expected_current + noise


def generate_dataset(seed: int = SEED) -> pd.DataFrame:
    """Generate paired synthetic magnet campaigns."""

    rng = np.random.default_rng(seed)
    records = []

    for magnet_number in range(1, N_MAGNETS + 1):
        magnet_id = f"MAG-{magnet_number:03d}"

        asymptotic_current = rng.normal(12000, 300)
        amplitude = rng.uniform(3000, 4000)
        tau = rng.uniform(3, 7)

        if magnet_id in LOW_PERFORMANCE_MAGNETS:
            asymptotic_current -= 1800

        for lab_id, config in LABORATORIES.items():
            campaign_id = f"CMP-{lab_id[-1]}-{magnet_number:03d}"

            campaign_current = (
                asymptotic_current
                + config["current_offset"]
                + rng.normal(0, 100)
            )

            quench_numbers = np.arange(1, N_QUENCHES + 1)

            currents = training_curve(
                quench_numbers=quench_numbers,
                asymptotic_current=campaign_current,
                amplitude=amplitude,
                tau=tau,
                noise_std=150.0,
                rng=rng,
            )

            temperatures = rng.normal(
                loc=1.9,
                scale=0.02,
                size=N_QUENCHES,
            )

            for number, current, temperature in zip(
                quench_numbers, currents, temperatures
            ):
                records.append({
                    "lab_id": lab_id,
                    "magnet_id": magnet_id,
                    "magnet_type": "Dipole",
                    "campaign_id": campaign_id,
                    "test_date": config["test_date"],
                    "quench_number": int(number),
                    "current_A": round(float(current), 2),
                    "temperature_K": round(float(temperature), 3),
                })

    return pd.DataFrame(records)


def export_lab_a(dataset: pd.DataFrame) -> None:
    """Export Laboratory A data as CSV in amperes."""

    lab_data = dataset.loc[
        dataset["lab_id"] == "LAB-A"
    ].copy()

    lab_data = inject_quality_issues(
        lab_data,
        seed=123,
    )

    lab_data.to_csv(
        OUTPUT_DIR / "lab_a.csv",
        index=False,
    )

def export_lab_b(dataset: pd.DataFrame) -> None:
    """Export Laboratory B data as JSON in kiloamperes."""

    lab_data = dataset.loc[
        dataset["lab_id"] == "LAB-B"
    ].copy()

    lab_data = inject_quality_issues(
        lab_data,
        seed=456,
    )

    lab_data["current_A"] = (
        lab_data["current_A"] / 1000
    ).round(5)

    lab_data = lab_data.rename(columns={
        "lab_id": "laboratory",
        "magnet_id": "magnet",
        "magnet_type": "type",
        "campaign_id": "campaign",
        "test_date": "date",
        "quench_number": "event",
        "current_A": "current_kA",
    })

    lab_data.to_json(
        OUTPUT_DIR / "lab_b.json",
        orient="records",
        indent=2,
        double_precision=10,
    )

def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    dataset = generate_dataset()

    export_lab_a(dataset)
    export_lab_b(dataset)

    print("Synthetic dataset generated successfully.")
    print(f"Magnets: {dataset['magnet_id'].nunique()}")
    print(f"Campaigns: {dataset['campaign_id'].nunique()}")
    print(f"Total events: {len(dataset)}")
    print("\nEvents per laboratory:")
    print(dataset.groupby("lab_id").size())


if __name__ == "__main__":
    main()
