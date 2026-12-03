
import pandas as pd
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data" / "processed"

# Load leakage-safe datasets
train = pd.read_csv(DATA_DIR / "train_FD002_safe_normalized.csv")
val = pd.read_csv(DATA_DIR / "validation_FD002_safe_normalized.csv")

# Calculate RUL using the complete training trajectories
raw = pd.read_csv(
    PROJECT_ROOT / "data" / "raw" / "train_FD002.txt",
    sep=r"\s+",
    header=None
)

max_cycles = raw.groupby(0)[1].max()

sensor_columns = [
    f"sensor_{i}_normalized" for i in range(1, 22)
]

def create_features(df):
    df = df.sort_values(
        ["engine_id", "cycle"]
    ).copy()

    for sensor in sensor_columns:
        grouped = df.groupby("engine_id")[sensor]

        df[f"{sensor}_rolling_mean"] = grouped.transform(
            lambda x: x.rolling(window=3).mean()
        )

        df[f"{sensor}_rolling_std"] = grouped.transform(
            lambda x: x.rolling(window=3).std()
        )

        df[f"{sensor}_trend"] = grouped.diff()

    # Generate RUL for each observation
    df["RUL"] = (
        df["engine_id"].map(max_cycles) - df["cycle"]
    )

    # Remove rows with incomplete rolling windows
    df = df.dropna().reset_index(drop=True)

    return df


print("\nFD002 FEATURE ENGINEERING")
print("-------------------------")

train_features = create_features(train)
val_features = create_features(val)

# Select model features
feature_columns = (
    sensor_columns
    + [f"{s}_rolling_mean" for s in sensor_columns]
    + [f"{s}_rolling_std" for s in sensor_columns]
    + [f"{s}_trend" for s in sensor_columns]
    + ["cycle", "op_setting_1", "op_setting_2", "op_setting_3"]
)

# Keep metadata and target separately
output_columns = (
    ["engine_id", "operating_condition", "RUL"]
    + feature_columns
)

train_features = train_features[output_columns]
val_features = val_features[output_columns]

# Save processed datasets
train_features.to_csv(
    DATA_DIR / "train_FD002_features.csv",
    index=False
)

val_features.to_csv(
    DATA_DIR / "validation_FD002_features.csv",
    index=False
)

# Results
print("Training observations:", len(train_features))
print("Validation observations:", len(val_features))

print("Training engines:", train_features["engine_id"].nunique())
print("Validation engines:", val_features["engine_id"].nunique())

print("Total model features:", len(feature_columns))

print("\nTraining RUL summary:")
print(train_features["RUL"].describe().round(2))

print("\nMissing values:", train_features[feature_columns].isna().sum().sum())

print("\nSaved FD002 feature datasets!")
