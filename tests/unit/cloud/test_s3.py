from unittest.mock import Mock

import pytest

from greenledger.cloud.s3 import S3Archive


def test_upload_file_returns_s3_uri(tmp_path):
    file_path = tmp_path / "sample.jsonl"
    file_path.write_text('{"meter_id":"MTR-001"}', encoding="utf-8")

    client = Mock()
    archive = S3Archive("greenledger-data", client=client)

    result = archive.upload_file(file_path, "bronze/sample.jsonl")

    assert result == "s3://greenledger-data/bronze/sample.jsonl"
    client.upload_file.assert_called_once()


def test_upload_rejects_missing_file(tmp_path):
    archive = S3Archive("greenledger-data", client=Mock())

    with pytest.raises(FileNotFoundError):
        archive.upload_file(tmp_path / "missing.jsonl", "missing.jsonl")


def test_upload_directory(tmp_path):
    folder = tmp_path / "bronze"
    folder.mkdir()
    (folder / "data.jsonl").write_text("{}", encoding="utf-8")

    client = Mock()
    archive = S3Archive("greenledger-data", client=client)

    result = archive.upload_directory(folder, "archive/bronze")

    assert result == ["s3://greenledger-data/archive/bronze/data.jsonl"]
    client.upload_file.assert_called_once()
