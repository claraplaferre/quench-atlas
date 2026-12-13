
import numpy as np
import pandas as pd


def inject_quality_issues(
    dataset: pd.DataFrame,
    seed: int = 123,
) -> pd.DataFrame:
    """Inject controlled quality issues into laboratory data."""

    rng = np.random.default_rng(seed)

    corrupted = dataset.copy().reset_index(drop=True)

    selected = rng.choice(
        len(corrupted),
        size=14,
        replace=False,
    )

    # Missing current measurements
    corrupted.loc[selected[0:3], "current_A"] = np.nan

    # Invalid negative current measurements
    corrupted.loc[selected[3:5], "current_A"] = -500.0

    # Invalid experimental dates
    corrupted.loc[selected[5:7], "test_date"] = "invalid-date"

    # Exact duplicates
    duplicates = corrupted.loc[selected[7:12]].copy()

    # Conflicting duplicates
    conflicts = corrupted.loc[selected[12:14]].copy()

    conflicts["current_A"] = (
        conflicts["current_A"] + 750.0
    )

    return pd.concat(
        [corrupted, duplicates, conflicts],
        ignore_index=True,
    )
