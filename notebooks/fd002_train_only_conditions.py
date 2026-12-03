
import pandas as pd
import joblib

from pathlib import Path
from sklearn.model_selection import GroupShuffleSplit
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans

PROJECT_ROOT = Path(__file__).resolve().parents[1]

# 1. Load FD002 training data
columns = (
    ["engine_id", "cycle"]
    + [f"op_setting_{i}" for i in range(1, 4)]
    + [f"sensor_{i}" for i in range(1, 22)]
)

df = pd.read_csv(
    PROJECT_ROOT / "data" / "raw" / "train_FD002.txt",
    sep=r"\s+",
    header=None
)

df.columns = columns
df = df.sort_values(["engine_id", "cycle"]).reset_index(drop=True)

settings = ["op_setting_1", "op_setting_2", "op_setting_3"]
sensors = [f"sensor_{i}" for i in range(1, 22)]

# 2. Split by engine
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

# 3. Fit scaler ONLY on training engines
scaler = StandardScaler()

train_settings = scaler.fit_transform(train[settings])
val_settings = scaler.transform(val[settings])

# 4. Fit K-Means ONLY on training engines
kmeans = KMeans(
    n_clusters=6,
    random_state=42,
    n_init=10
)

train["operating_condition"] = kmeans.fit_predict(train_settings)
val["operating_condition"] = kmeans.predict(val_settings)

# 5. Calculate sensor statistics ONLY from training data
stats = train.groupby("operating_condition")[sensors].agg(
    ["mean", "std"]
)

def normalize_sensors(data):
    data = data.copy()

    for sensor in sensors:
        means = data["operating_condition"].map(
            stats[sensor]["mean"]
        )

        stds = data["operating_condition"].map(
            stats[sensor]["std"]
        ).replace(0, 1)

        data[f"{sensor}_normalized"] = (
            (data[sensor] - means) / stds
        )

    return data

train = normalize_sensors(train)
val = normalize_sensors(val)

# 6. Verify split and cluster results
print("\nFD002 TRAIN-ONLY CONDITION IDENTIFICATION")
print("----------------------------------------")

print("Training engines:", train["engine_id"].nunique())
print("Validation engines:", val["engine_id"].nunique())
print(
    "Common engines:",
    set(train["engine_id"]) & set(val["engine_id"])
)

print("\nTraining condition counts:")
print(train["operating_condition"].value_counts().sort_index())

print("\nValidation condition counts:")
print(val["operating_condition"].value_counts().sort_index())

print("\nTraining normalized Sensor 4:")
print(
    train.groupby("operating_condition")["sensor_4_normalized"]
    .agg(["mean", "std"]).round(3)
)

# 7. Save datasets and fitted objects
output_dir = PROJECT_ROOT / "data" / "processed"
model_dir = PROJECT_ROOT / "models"

train.to_csv(output_dir / "train_FD002_safe_normalized.csv", index=False)
val.to_csv(output_dir / "validation_FD002_safe_normalized.csv", index=False)

joblib.dump(scaler, model_dir / "fd002_condition_scaler.pkl")
joblib.dump(kmeans, model_dir / "fd002_condition_kmeans.pkl")
stats.to_pickle(output_dir / "fd002_condition_stats.pkl")

print("\nSaved leakage-safe datasets and fitted objects.")
print("Completed successfully!")
