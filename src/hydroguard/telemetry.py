"""Telemetry row schema and quality checks for normalized sensor readings."""

from dataclasses import dataclass
from datetime import datetime, timezone
import math
from typing import Iterable


@dataclass(frozen=True)
class TelemetryRow:
    timestamp: datetime
    sensor_id: str
    value: float
    unit: str

    @classmethod
    def from_mapping(cls, row):
        """Validate and convert one normalized telemetry mapping."""
        missing = [name for name in ("timestamp", "sensor_id", "value", "unit") if name not in row]
        if missing:
            raise ValueError(f"missing fields: {', '.join(missing)}")
        sensor_id, unit = str(row["sensor_id"]).strip(), str(row["unit"]).strip()
        if not sensor_id:
            raise ValueError("sensor_id must not be empty")
        if not unit:
            raise ValueError("unit must not be empty")
        try:
            timestamp = datetime.fromisoformat(str(row["timestamp"]).strip().replace("Z", "+00:00"))
        except (TypeError, ValueError) as exc:
            raise ValueError("timestamp must be a valid ISO 8601 datetime") from exc
        if timestamp.tzinfo is None:
            raise ValueError("timestamp must include a timezone")
        try:
            value = float(row["value"])
        except (TypeError, ValueError) as exc:
            raise ValueError("value must be numeric") from exc
        if not math.isfinite(value):
            raise ValueError("value must be finite")
        return cls(timestamp.astimezone(timezone.utc), sensor_id, value, unit)


def audit_rows(rows: Iterable):
    """Normalize rows and report malformed or duplicate sensor timestamps.

    Returns a dictionary with valid ``TelemetryRow`` objects, issue records,
    and counts. Input row order is preserved.
    """
    valid, issues, seen = [], [], set()
    total = 0
    for index, raw in enumerate(rows, start=1):
        total += 1
        try:
            row = raw if isinstance(raw, TelemetryRow) else TelemetryRow.from_mapping(raw)
        except (TypeError, ValueError) as exc:
            issues.append({"row": index, "code": "invalid_row", "message": str(exc)})
            continue
        key = (row.timestamp, row.sensor_id)
        if key in seen:
            issues.append({"row": index, "code": "duplicate_sensor_timestamp", "message": f"duplicate reading for {row.sensor_id} at {row.timestamp.isoformat()}"})
            continue
        seen.add(key)
        valid.append(row)
    return {"total": total, "valid_count": len(valid), "issue_count": len(issues), "valid_rows": valid, "issues": issues}


def run(rows=()):
    """Run the telemetry quality audit."""
    result = audit_rows(rows)
    return {"status": "ok" if not result["issues"] else "needs_review", **result}
