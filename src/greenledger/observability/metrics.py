import json
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from pathlib import Path


@dataclass
class PipelineEvent:
    stage: str
    status: str
    records_in: int = 0
    records_out: int = 0
    duration_seconds: float = 0.0
    error: str | None = None
    timestamp: str = field(
        default_factory=lambda: datetime.now(UTC).isoformat()
    )

    def __post_init__(self):
        if not self.stage.strip():
            raise ValueError("Stage cannot be empty")
        if self.status not in {"SUCCESS", "FAILED", "SKIPPED"}:
            raise ValueError("Invalid pipeline status")
        if self.records_in < 0 or self.records_out < 0:
            raise ValueError("Record counts cannot be negative")
        if self.duration_seconds < 0:
            raise ValueError("Duration cannot be negative")


class PipelineMetrics:
    def __init__(self):
        self.events: list[PipelineEvent] = []

    def record(self, event: PipelineEvent) -> None:
        self.events.append(event)

    def summary(self) -> dict:
        return {
            "generated_at": datetime.now(UTC).isoformat(),
            "total_stages": len(self.events),
            "successful_stages": sum(
                e.status == "SUCCESS" for e in self.events
            ),
            "failed_stages": sum(
                e.status == "FAILED" for e in self.events
            ),
            "skipped_stages": sum(
                e.status == "SKIPPED" for e in self.events
            ),
            "records_in": sum(e.records_in for e in self.events),
            "records_out": sum(e.records_out for e in self.events),
            "total_duration_seconds": sum(
                e.duration_seconds for e in self.events
            ),
            "events": [asdict(e) for e in self.events],
        }

    def write_report(self, output_path: str | Path) -> Path:
        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            json.dumps(self.summary(), indent=2),
            encoding="utf-8",
        )
        return path
