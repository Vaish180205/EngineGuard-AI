
import pandas as pd
from pathlib import Path
from sklearn.model_selection import GroupShuffleSplit

PROJECT_ROOT = Path(__file__).resolve().parents[1]

df = pd.read_csv(
    PROJECT_ROOT / "data" / "processed" / "train_FD002_conditions.csv"
)

# 1. Identify sensor columns
sensor_columns = [f"sensor_{i}" for i in range(1, 22)]

# 2. Split by engine ID to prevent engine leakage
splitter = GroupShuffleSplit(
    n_splits=1,
    test_size=0.2,
    random_state=42
)

train_idx, val_idx = next(
    splitter.split(df, groups=df["engine_id"])
)

train = df.iloc[train_idx].copy()
val = df.iloc[val_idx].copy()

print("\nFD002 ENGINE-WISE SPLIT")
print("-----------------------")
print("Training observations:", len(train))
print("Validation observations:", len(val))
print("Training engines:", train["engine_id"].nunique())
print("Validation engines:", val["engine_id"].nunique())

# 3. Calculate statistics using training data ONLY
stats = train.groupby("operating_condition")[sensor_columns].agg(
    ["mean", "std"]
)

# 4. Apply training statistics to both datasets
def normalize_by_condition(data, stats):
    data = data.copy()

    for sensor in sensor_columns:
        means = data["operating_condition"].map(
            stats[sensor]["mean"]
        )
        stds = data["operating_condition"].map(
            stats[sensor]["std"]
        )

        data[f"{sensor}_normalized"] = (
            (data[sensor] - means) / stds
        )

    return data


train_normalized = normalize_by_condition(train, stats)
val_normalized = normalize_by_condition(val, stats)

# 5. Check that engines do not overlap
common_engines = set(train["engine_id"]) & set(val["engine_id"])

print("\nCommon engines:", common_engines)

# 6. Check normalized training statistics
print("\nTRAINING NORMALIZED SENSOR 4")
print(
    train_normalized.groupby("operating_condition")[
        "sensor_4_normalized"
    ].agg(["mean", "std"]).round(3)
)

# 7. Save separate datasets
output_dir = PROJECT_ROOT / "data" / "processed"

train_normalized.to_csv(
    output_dir / "train_FD002_safe_normalized.csv",
    index=False
)

val_normalized.to_csv(
    output_dir / "validation_FD002_safe_normalized.csv",
    index=False
)

stats.to_pickle(output_dir / "fd002_condition_stats.pkl")

print("\nSaved training, validation and condition statistics.")
print("Leakage-safe normalization completed!")
