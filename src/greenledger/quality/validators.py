
from collections import Counter
from datetime import datetime
from typing import Any

from greenledger.quality.exceptions import ValidationConfigurationError
from greenledger.quality.models import (
    ValidationIssue,
    ValidationReport,
)


class RecordValidator:
    def __init__(self, source_name: str):
        supported_sources = {
            "smart_meter_csv",
            "meter_csv",
            "field_agent_json",
        }

        if source_name not in supported_sources:
            raise ValidationConfigurationError(
                f"Unsupported source: {source_name}"
            )

        self.source_name = source_name

    def validate(
        self,
        records: list[dict[str, Any]],
    ) -> ValidationReport:
        if self.source_name in {"smart_meter_csv", "meter_csv"}:
            issues = self._validate_meters(records)
        else:
            issues = self._validate_agents(records)

        invalid_indices = {
            issue.record_index
            for issue in issues
            if issue.severity == "ERROR"
        }

        return ValidationReport(
            source_name=self.source_name,
            total_records=len(records),
            valid_records=len(records) - len(invalid_indices),
            invalid_records=len(invalid_indices),
            issues=issues,
        )

    @staticmethod
    def _issue(
        index: int,
        field: str,
        rule: str,
        message: str,
    ) -> ValidationIssue:
        return ValidationIssue(
            record_index=index,
            field=field,
            rule=rule,
            message=message,
        )

    def _validate_meters(
        self,
        records: list[dict[str, Any]],
    ) -> list[ValidationIssue]:
        issues = []
        required = (
            "meter_id",
            "reading_timestamp",
            "consumption_kwh",
            "region",
        )

        # A meter can legitimately have multiple readings.
        # Duplicate readings are identified by meter + timestamp.
        reading_keys = []

        for index, record in enumerate(records):
            for field in required:
                if record.get(field) in (None, ""):
                    issues.append(
                        self._issue(
                            index,
                            field,
                            "required",
                            f"Missing required field: {field}",
                        )
                    )

            meter_id = record.get("meter_id")
            timestamp = record.get("reading_timestamp")

            if isinstance(meter_id, str) and timestamp is not None:
                reading_keys.append((index, meter_id, str(timestamp)))

            try:
                consumption = float(record.get("consumption_kwh"))
                if consumption < 0:
                    raise ValueError
            except (TypeError, ValueError):
                issues.append(
                    self._issue(
                        index,
                        "consumption_kwh",
                        "non_negative_numeric",
                        "Consumption must be a non-negative number",
                    )
                )

            try:
                parsed = datetime.fromisoformat(str(timestamp))
                if parsed.tzinfo is None or parsed.utcoffset() is None:
                    raise ValueError
            except (TypeError, ValueError):
                issues.append(
                    self._issue(
                        index,
                        "reading_timestamp",
                        "timezone_aware",
                        "Timestamp must be valid and timezone-aware",
                    )
                )

        counts = Counter(
            (meter_id, timestamp)
            for _, meter_id, timestamp in reading_keys
        )

        for index, meter_id, timestamp in reading_keys:
            if counts[(meter_id, timestamp)] > 1:
                issues.append(
                    self._issue(
                        index,
                        "reading_timestamp",
                        "unique_meter_reading",
                        "Duplicate meter reading detected",
                    )
                )

        return issues

    def _validate_agents(
        self,
        records: list[dict[str, Any]],
    ) -> list[ValidationIssue]:
        issues = []
        required = (
            "agent_id",
            "submission_id",
            "submitted_at",
            "readings",
        )

        submission_ids = []

        for index, record in enumerate(records):
            for field in required:
                if record.get(field) in (None, ""):
                    issues.append(
                        self._issue(
                            index,
                            field,
                            "required",
                            f"Missing required field: {field}",
                        )
                    )

            submission_id = record.get("submission_id")
            if isinstance(submission_id, str):
                submission_ids.append((index, submission_id))

            if not isinstance(record.get("readings"), list):
                issues.append(
                    self._issue(
                        index,
                        "readings",
                        "list_type",
                        "Readings must be a list",
                    )
                )

            try:
                parsed = datetime.fromisoformat(
                    str(record.get("submitted_at"))
                )
                if parsed.tzinfo is None or parsed.utcoffset() is None:
                    raise ValueError
            except (TypeError, ValueError):
                issues.append(
                    self._issue(
                        index,
                        "submitted_at",
                        "timezone_aware",
                        "Submission timestamp must be valid and timezone-aware",
                    )
                )

        counts = Counter(
            submission_id
            for _, submission_id in submission_ids
        )

        for index, submission_id in submission_ids:
            if counts[submission_id] > 1:
                issues.append(
                    self._issue(
                        index,
                        "submission_id",
                        "unique_submission",
                        "Duplicate submission ID detected",
                    )
                )

        return issues
