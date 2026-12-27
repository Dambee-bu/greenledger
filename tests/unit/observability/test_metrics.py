import json

import pytest

from greenledger.observability.metrics import (
    PipelineEvent,
    PipelineMetrics,
)


def test_pipeline_metrics_summary():
    metrics = PipelineMetrics()

    metrics.record(
        PipelineEvent(
            stage="ingestion",
            status="SUCCESS",
            records_in=10,
            records_out=10,
            duration_seconds=2.5,
        )
    )

    metrics.record(
        PipelineEvent(
            stage="transformation",
            status="FAILED",
            records_in=10,
            records_out=8,
            duration_seconds=1.5,
            error="Test failure",
        )
    )

    summary = metrics.summary()

    assert summary["total_stages"] == 2
    assert summary["successful_stages"] == 1
    assert summary["failed_stages"] == 1
    assert summary["records_in"] == 20
    assert summary["records_out"] == 18
    assert summary["total_duration_seconds"] == 4.0


def test_metrics_report_is_written(tmp_path):
    metrics = PipelineMetrics()
    metrics.record(
        PipelineEvent(stage="ingestion", status="SUCCESS")
    )

    path = metrics.write_report(tmp_path / "reports" / "metrics.json")

    assert path.exists()
    data = json.loads(path.read_text(encoding="utf-8"))
    assert data["successful_stages"] == 1


def test_invalid_event_is_rejected():
    with pytest.raises(ValueError):
        PipelineEvent(stage="", status="SUCCESS")


def test_negative_record_count_is_rejected():
    with pytest.raises(ValueError):
        PipelineEvent(
            stage="ingestion",
            status="SUCCESS",
            records_in=-1,
        )
