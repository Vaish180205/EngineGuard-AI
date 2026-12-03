
import pandas as pd
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

df = pd.read_csv(
    PROJECT_ROOT / "data" / "processed" / "train_FD002_conditions.csv"
)

sensors = ["sensor_4", "sensor_7", "sensor_9", "sensor_11"]

print("\nFD002 SENSOR BEHAVIOUR BY OPERATING CONDITION")
print("---------------------------------------------")

for sensor in sensors:
    print(f"\n{sensor.upper()}")

    summary = df.groupby("operating_condition")[sensor].agg(
        ["mean", "std", "min", "max"]
    ).round(3)

    print(summary)

print("\nAnalysis completed!")
