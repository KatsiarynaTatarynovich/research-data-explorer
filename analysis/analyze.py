import argparse
import json
import csv
import math
import statistics
from pathlib import Path

parser = argparse.ArgumentParser(description="Calculate summary statistics for measurement CSV.")

parser.add_argument(
    "--input",
    type=Path,
    required=True,
    help="Path to the input CSV file"
)

parser.add_argument(
    "--output",
    type=Path,
    required=True,
    help="Path to the output JSON file"
)

args = parser.parse_args()
input_path = args.input
output_path = args.output

groups = {}

with input_path.open(encoding="utf-8-sig", newline="") as file:
    reader = csv.DictReader(file)

    required_columns = {"sample_code", "measurement_type", "value", "unit"}

    actual_columns = set(reader.fieldnames or [])
    missing_columns = required_columns - actual_columns

    if missing_columns:
        raise ValueError(f"Missing required columns: {', '.join(sorted(missing_columns))}")

    for record_number, row in enumerate(reader, start=1):
        raw_value = row.get('value')

        if raw_value is None or raw_value.strip() == "":
            raise ValueError(f"Record {record_number}: 'value' is required")

        try:
            value = float(raw_value)
        except ValueError:
            raise ValueError(f"Record {record_number}: 'value' must be a number") from None

        if not math.isfinite(value):
            raise ValueError(f"Record {record_number}: 'value' must be a finite number")

        measurement_type = row.get('measurement_type')
        unit = row.get('unit')

        if measurement_type is None or measurement_type.strip() == "":
            raise ValueError(f"Record {record_number}: 'measurement_type' is required")

        if unit is None or unit.strip() == "":
            raise ValueError(f"Record {record_number}: 'unit' is required")

        key = (measurement_type.strip(), unit.strip())

        if key not in groups:
            groups[key] = []
        groups[key].append(value)

        print(
            f"Record {record_number}: sample {row.get('sample_code')}, "
            f"value {row.get('value')} {row.get('unit')}"
        )

summary = []
for (measurement_type, unit), values in groups.items():
    count = len(values)
    mean = statistics.mean(values)
    median = statistics.median(values)
    minimum = min(values)
    maximum = max(values)

    summary.append({
        "measurement_type": measurement_type,
        "unit": unit,
        "count": count,
        "mean": mean,
        "median": median,
        "min": minimum,
        "max": maximum
    })

    print(f"{measurement_type} ({unit})")
    print(f"  Count: {count}")
    print(f"  Mean: {mean}")
    print(f"  Median: {median}")
    print(f"  Min: {minimum}")
    print(f"  Max: {maximum}")

with output_path.open("w", encoding="utf-8") as file:
    json.dump(summary, file, ensure_ascii=False, indent=2, allow_nan=False)

print(f"Report saved to {output_path}")
