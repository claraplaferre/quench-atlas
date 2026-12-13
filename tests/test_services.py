
import json
from datetime import date

import numpy as np
import pandas as pd

from src.services import dataframe_to_records


def test_dataframe_serialisation():
    dataframe = pd.DataFrame({
        "magnet_id": ["MAG-001"],
        "current": [12.5],
    })

    records = dataframe_to_records(dataframe)

    assert records == [
        {
            "magnet_id": "MAG-001",
            "current": 12.5,
        }
    ]


def test_missing_value_serialisation():
    dataframe = pd.DataFrame({
        "estimate": [np.nan],
    })

    records = dataframe_to_records(dataframe)

    assert records[0]["estimate"] is None


def test_infinite_value_serialisation():
    dataframe = pd.DataFrame({
        "estimate": [np.inf, -np.inf],
    })

    records = dataframe_to_records(dataframe)

    assert records[0]["estimate"] is None
    assert records[1]["estimate"] is None


def test_date_serialisation():
    dataframe = pd.DataFrame({
        "test_date": [date(2026, 10, 12)],
    })

    records = dataframe_to_records(dataframe)

    assert records[0]["test_date"].startswith(
        "2026-10-12"
    )


def test_empty_dataframe():
    dataframe = pd.DataFrame()

    assert dataframe_to_records(dataframe) == []


def test_standard_json_compatibility():
    dataframe = pd.DataFrame({
        "estimate": [12.5, np.nan, np.inf],
    })

    records = dataframe_to_records(dataframe)

    serialised = json.dumps(
        records,
        allow_nan=False,
    )

    assert isinstance(serialised, str)
