import pandas as pd
import argparse
import math
import json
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

data = pd.read_csv(input_path, dtype=str, keep_default_na=False, encoding="utf-8-sig",)

required_columns = {
    "sample_code",
    "measurement_type",
    "value",
    "unit",
}

missing_columns = required_columns - set(data.columns)
if missing_columns:
    raise ValueError(f"Missing required columns: {', '.join(sorted(missing_columns))}")

raw_values = data['value'].str.strip()
empty_values = raw_values.eq('')
print(empty_values)

if empty_values.any():
    record_numbers = (data.index[empty_values] + 1).tolist()
    raise ValueError(f"Missing value in records: {record_numbers}")

numeric_values = pd.to_numeric(raw_values, errors='coerce')

invalid_values = numeric_values.isna()

if invalid_values.any():
    record_numbers = (data.index[invalid_values] + 1).tolist()
    raise ValueError(f"Invalid numeric value in records: {record_numbers}")

non_finite_values = ~numeric_values.map(math.isfinite)

if non_finite_values.any():
    record_numbers = (data.index[non_finite_values] + 1).tolist()
    raise ValueError(f"Non-finite numeric value in records: {record_numbers}")

data['value'] = numeric_values

for column in ["measurement_type", "unit"]:
    data[column] = data[column].str.strip()

    empty_values = data[column].eq('')
    if empty_values.any():
        record_numbers = (data.index[empty_values] + 1).tolist()
        raise ValueError(f"Missing value in column '{column}' in records: {record_numbers}")

summary = (data.groupby(['measurement_type', 'unit'])['value'].agg(['count', 'mean', 'median', 'min', 'max']).reset_index())


print(data)
print(data.dtypes)
print(data['value'])
print(summary)

record = summary.to_dict(orient='records')

with open(output_path, 'w', encoding='utf-8') as file:
    json.dump(record, file, ensure_ascii=False, indent=2, allow_nan=False)

print(f"Summary written to {output_path}")