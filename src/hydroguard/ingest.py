import csv
from pathlib import Path

REQUIRED = {"timestamp", "sensor_id", "value", "unit"}

def read_battledim_csv(path):
    """Read a normalized BattLeDIM telemetry CSV."""
    with Path(path).open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        missing = REQUIRED - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"missing columns: {', '.join(sorted(missing))}")
        rows = []
        for row in reader:
            try:
                value = float(row["value"])
            except (TypeError, ValueError) as exc:
                raise ValueError(f"invalid value for sensor {row['sensor_id']}") from exc
            rows.append({"timestamp": row["timestamp"], "sensor_id": row["sensor_id"], "value": value, "unit": row["unit"]})
        return rows
