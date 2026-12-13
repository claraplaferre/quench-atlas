
import json

import pytest

from src.extraction import extract_file


def test_extract_csv(tmp_path):
    file_path = tmp_path / "sample.csv"

    file_path.write_text(
        "magnet_id,current_A\n"
        "MAG-001,8400\n"
        "MAG-002,8700\n",
        encoding="utf-8",
    )

    records = extract_file(file_path)

    assert len(records) == 2
    assert records[0]["source_file"] == "sample.csv"
    assert records[0]["source_row"] == 1
    assert records[0]["raw_payload"]["current_A"] == "8400"
    assert records[1]["source_row"] == 2


def test_extract_json(tmp_path):
    file_path = tmp_path / "sample.json"

    data = [
        {"magnet": "MAG-001", "current_kA": 8.4}
    ]

    file_path.write_text(
        json.dumps(data),
        encoding="utf-8",
    )

    records = extract_file(file_path)

    assert len(records) == 1
    assert records[0]["source_file"] == "sample.json"
    assert records[0]["source_row"] == 1
    assert records[0]["raw_payload"] == data[0]


def test_unsupported_format(tmp_path):
    file_path = tmp_path / "sample.txt"

    with pytest.raises(ValueError, match="Unsupported"):
        extract_file(file_path)


def test_invalid_json_structure(tmp_path):
    file_path = tmp_path / "sample.json"

    file_path.write_text(
        '{"magnet": "MAG-001"}',
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="JSON array"):
        extract_file(file_path)


def test_invalid_json_record(tmp_path):
    file_path = tmp_path / "sample.json"

    file_path.write_text(
        '[123]',
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="Expected an object"):
        extract_file(file_path)


def test_empty_csv(tmp_path):
    file_path = tmp_path / "sample.csv"

    file_path.write_text(
        "magnet_id,current_A\n",
        encoding="utf-8",
    )

    assert extract_file(file_path) == []
