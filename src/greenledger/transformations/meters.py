
from datetime import UTC, datetime
from typing import Any

from greenledger.transformations.exceptions import TransformationDataError


class MeterTransformer:
    REQUIRED_FIELDS = {
        "meter_id",
        "reading_timestamp",
        "consumption_kwh",
        "region",
    }

    def transform(
        self,
        records: list[dict[str, Any]],
    ) -> tuple[list[dict[str, Any]], int]:
        transformed = []
        rejected = 0
        seen = set()

        for record in records:
            try:
                missing = self.REQUIRED_FIELDS - record.keys()
                if missing:
                    raise TransformationDataError(
                        f"Missing fields: {sorted(missing)}"
                    )

                meter_id = str(record["meter_id"]).strip()
                region = str(record["region"]).strip()

                if not meter_id or not region:
                    raise TransformationDataError(
                        "Meter ID and region cannot be empty"
                    )

                timestamp = datetime.fromisoformat(
                    str(record["reading_timestamp"])
                )

                if timestamp.tzinfo is None or timestamp.utcoffset() is None:
                    raise TransformationDataError(
                        "Timestamp must include timezone information"
                    )

                timestamp_utc = timestamp.astimezone(UTC)

                consumption = float(record["consumption_kwh"])

                if not 0 <= consumption < float("inf"):
                    raise TransformationDataError(
                        "Consumption must be finite and non-negative"
                    )

                reading_key = (meter_id, timestamp_utc)

                if reading_key in seen:
                    rejected += 1
                    continue

                seen.add(reading_key)

                transformed.append({
                    "meter_id": meter_id,
                    "reading_timestamp": timestamp_utc.isoformat(),
                    "consumption_kwh": round(consumption, 4),
                    "region": region,
                    "transformed_at": datetime.now(UTC).isoformat(),
                })

            except (TypeError, ValueError, OverflowError, TransformationDataError):
                rejected += 1

        return transformed, rejected
