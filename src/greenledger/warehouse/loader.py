from datetime import UTC, datetime
from typing import Any
from uuid import UUID

from sqlalchemy import text
from sqlalchemy.engine import Engine


class WarehouseLoader:
    def __init__(self, engine: Engine):
        self.engine = engine

    def load_records(
        self,
        records: list[dict[str, Any]],
        extraction_id: UUID,
    ) -> int:
        if not isinstance(records, list):
            raise TypeError("records must be a list")

        inserted = 0

        ordered_records = sorted(
            records,
            key=lambda item: (
                str(item["meter_id"]),
                datetime.fromisoformat(
                    str(item["reading_timestamp"])
                ),
            ),
        )

        with self.engine.begin() as connection:
            for record in ordered_records:
                meter_id = str(record["meter_id"]).strip()
                region = str(record["region"]).strip()
                timestamp = datetime.fromisoformat(
                    str(record["reading_timestamp"])
                )
                consumption = float(record["consumption_kwh"])

                if timestamp.tzinfo is None or timestamp.utcoffset() is None:
                    raise ValueError("Reading timestamp must be timezone-aware")

                if not meter_id or not region:
                    raise ValueError("Meter ID and region are required")

                if not 0 <= consumption < float("inf"):
                    raise ValueError("Consumption must be finite and non-negative")

                timestamp = timestamp.astimezone(UTC)
                reading_date = timestamp.date()

                # Serialize changes to a meter's dimension history.
                connection.execute(
                    text(
                        "SELECT pg_advisory_xact_lock(hashtext(:meter_id))"
                    ),
                    {"meter_id": meter_id},
                )

                # Ensure the date dimension contains this reading date.
                connection.execute(
                    text("""
                        INSERT INTO warehouse.dim_date (
                            date_key, calendar_date, year, quarter,
                            month, month_name, day_of_month,
                            day_of_week, is_weekend
                        )
                        VALUES (
                            :date_key, :calendar_date, :year, :quarter,
                            :month, :month_name, :day_of_month,
                            :day_of_week, :is_weekend
                        )
                        ON CONFLICT (calendar_date) DO NOTHING
                    """),
                    {
                        "date_key": int(reading_date.strftime("%Y%m%d")),
                        "calendar_date": reading_date,
                        "year": reading_date.year,
                        "quarter": (reading_date.month - 1) // 3 + 1,
                        "month": reading_date.month,
                        "month_name": reading_date.strftime("%B"),
                        "day_of_month": reading_date.day,
                        "day_of_week": reading_date.isoweekday(),
                        "is_weekend": reading_date.isoweekday() >= 6,
                    },
                )

                # Find the dimension version valid at the reading timestamp.
                dimension = connection.execute(
                    text("""
                        SELECT meter_key, region
                        FROM warehouse.dim_meter
                        WHERE meter_id = :meter_id
                          AND valid_from <= :timestamp
                          AND (valid_to IS NULL OR valid_to > :timestamp)
                        ORDER BY valid_from DESC
                        LIMIT 1
                        FOR UPDATE
                    """),
                    {
                        "meter_id": meter_id,
                        "timestamp": timestamp,
                    },
                ).mappings().first()

                if dimension:
                    meter_key = dimension["meter_key"]

                else:
                    current = connection.execute(
                        text("""
                            SELECT meter_key, region, valid_from
                            FROM warehouse.dim_meter
                            WHERE meter_id = :meter_id
                              AND is_current = TRUE
                            FOR UPDATE
                        """),
                        {"meter_id": meter_id},
                    ).mappings().first()

                    if current and timestamp < current["valid_from"]:
                        # A late-arriving historical reading.
                        meter_key = connection.execute(
                            text("""
                                INSERT INTO warehouse.dim_meter (
                                    meter_id, region, valid_from,
                                    valid_to, is_current
                                )
                                VALUES (
                                    :meter_id, :region, :timestamp,
                                    :valid_to, FALSE
                                )
                                RETURNING meter_key
                            """),
                            {
                                "meter_id": meter_id,
                                "region": region,
                                "timestamp": timestamp,
                                "valid_to": current["valid_from"],
                            },
                        ).scalar_one()

                    elif current and current["region"] == region:
                        # Reuse the current dimension version when the region is unchanged.
                        meter_key = current["meter_key"]

                    elif current and timestamp == current["valid_from"]:
                        # Correct the region when a change occurs at the version's start.
                        connection.execute(
                            text("""
                                UPDATE warehouse.dim_meter
                                SET region = :region
                                WHERE meter_key = :meter_key
                            """),
                            {"region": region, "meter_key": current["meter_key"]},
                        )
                        meter_key = current["meter_key"]

                    elif current:
                        # Region changed: close the previous version and create a new one.
                        connection.execute(
                            text("""
                                UPDATE warehouse.dim_meter
                                SET valid_to = :timestamp,
                                is_current = FALSE
                                WHERE meter_key = :meter_key
                            """),
                            {
                                "timestamp": timestamp,
                                "meter_key": current["meter_key"],
                            },
                        )

                        meter_key = connection.execute(
                            text("""
                                INSERT INTO warehouse.dim_meter (
                                meter_id, region, valid_from, is_current
                                )
                                VALUES (
                                    :meter_id, :region, :timestamp, TRUE
                                )
                                RETURNING meter_key
                            """),
                            {
                                "meter_id": meter_id,
                                "region": region,
                                "timestamp": timestamp,
                            },
                        ).scalar_one()

                    else:
                        meter_key = connection.execute(
                            text("""
                                INSERT INTO warehouse.dim_meter (
                                    meter_id, region, valid_from, is_current
                                )
                                VALUES (
                                    :meter_id, :region, :timestamp, TRUE
                                )
                                RETURNING meter_key
                            """),
                            {
                                "meter_id": meter_id,
                                "region": region,
                                "timestamp": timestamp,
                            },
                        ).scalar_one()

                result = connection.execute(
                    text("""
                        INSERT INTO warehouse.fact_meter_reading (
                            meter_key, date_key, reading_timestamp,
                            consumption_kwh, source_extraction_id
                        )
                        VALUES (
                            :meter_key, :date_key, :timestamp,
                            :consumption, :extraction_id
                        )
                        ON CONFLICT (meter_key, reading_timestamp)
                        DO NOTHING
                    """),
                    {
                        "meter_key": meter_key,
                        "date_key": int(reading_date.strftime("%Y%m%d")),
                        "timestamp": timestamp,
                        "consumption": consumption,
                        "extraction_id": extraction_id,
                    },
                )

                inserted += max(result.rowcount, 0)

        return inserted



