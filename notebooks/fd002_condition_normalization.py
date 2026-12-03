
import pandas as pd
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

df = pd.read_csv(
    PROJECT_ROOT / "data" / "processed" / "train_FD002_conditions.csv"
)

sensor_columns = [f"sensor_{i}" for i in range(1, 22)]

for sensor in sensor_columns:
    grouped = df.groupby("operating_condition")[sensor]

    condition_mean = grouped.transform("mean")
    condition_std = grouped.transform("std")

    df[f"{sensor}_normalized"] = (
        (df[sensor] - condition_mean) / condition_std
    )

output_path = (
    PROJECT_ROOT / "data" / "processed" /
    "train_FD002_normalized.csv"
)

df.to_csv(output_path, index=False)

print("\nFD002 CONDITION NORMALIZATION")
print("--------------------------------")
print("Original sensor features:", len(sensor_columns))
print("Normalized sensor features:", len(sensor_columns))
print("Total observations:", len(df))

print("\nNormalized Sensor 4 statistics:")
print(
    df.groupby("operating_condition")["sensor_4_normalized"]
    .agg(["mean", "std"])
    .round(3)
)

print("\nSaved at:", output_path)
