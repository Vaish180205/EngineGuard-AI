
import pandas as pd
import numpy as np
import joblib

from pathlib import Path
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data" / "processed"
MODEL_DIR = PROJECT_ROOT / "models"

# Load leakage-safe datasets
train = pd.read_csv(DATA_DIR / "train_FD002_safe_normalized.csv")
val = pd.read_csv(DATA_DIR / "validation_FD002_safe_normalized.csv")

# Load the previously saved engineered features
train_features = pd.read_csv(DATA_DIR / "train_FD002_features.csv")
val_features = pd.read_csv(DATA_DIR / "validation_FD002_features.csv")

# Normalized feature columns
normalized_sensors = [
    f"sensor_{i}_normalized" for i in range(1, 22)
]

# Original raw sensor columns
raw_sensors = [
    f"sensor_{i}" for i in range(1, 22)
]

# Create a comparison dataset using raw sensor readings
metadata = ["engine_id", "cycle", "operating_condition", "RUL"]

raw_train = train_features[metadata].merge(
    train[["engine_id", "cycle"] + raw_sensors],
    on=["engine_id", "cycle"],
    how="left"
)

raw_val = val_features[metadata].merge(
    val[["engine_id", "cycle"] + raw_sensors],
    on=["engine_id", "cycle"],
    how="left"
)

def get_features(df, use_normalized):

    if use_normalized:
        sensor_cols = normalized_sensors
    else:
        sensor_cols = raw_sensors

    rolling_mean = [
        f"{sensor}_rolling_mean" for sensor in sensor_cols
    ]

    rolling_std = [
        f"{sensor}_rolling_std" for sensor in sensor_cols
    ]

    trends = [
        f"{sensor}_trend" for sensor in sensor_cols
    ]

    # For raw data, calculate rolling features
    if not use_normalized:
        df = df.sort_values(["engine_id", "cycle"]).copy()

        for sensor in raw_sensors:
            grouped = df.groupby("engine_id")[sensor]

            df[f"{sensor}_rolling_mean"] = grouped.transform(
                lambda x: x.rolling(3).mean()
            )

            df[f"{sensor}_rolling_std"] = grouped.transform(
                lambda x: x.rolling(3).std()
            )

            df[f"{sensor}_trend"] = grouped.diff()

        df = df.dropna().copy()

    feature_cols = (
        sensor_cols + rolling_mean + rolling_std + trends
        + ["cycle", "op_setting_1", "op_setting_2", "op_setting_3"]
    )

    return df[feature_cols], df["RUL"]


# Build raw feature datasets
raw_train["op_setting_1"] = train_features["op_setting_1"]
raw_train["op_setting_2"] = train_features["op_setting_2"]
raw_train["op_setting_3"] = train_features["op_setting_3"]

raw_val["op_setting_1"] = val_features["op_setting_1"]
raw_val["op_setting_2"] = val_features["op_setting_2"]
raw_val["op_setting_3"] = val_features["op_setting_3"]

# Prepare normalized features
X_train_norm = train_features[
    normalized_sensors
    + [f"{s}_rolling_mean" for s in normalized_sensors]
    + [f"{s}_rolling_std" for s in normalized_sensors]
    + [f"{s}_trend" for s in normalized_sensors]
    + ["cycle", "op_setting_1", "op_setting_2", "op_setting_3"]
]

X_val_norm = val_features[X_train_norm.columns]

y_train_norm = train_features["RUL"]
y_val_norm = val_features["RUL"]

# Prepare raw features
X_train_raw, y_train_raw = get_features(raw_train, False)
X_val_raw, y_val_raw = get_features(raw_val, False)

# Train and compare
results = []

for name, X_train, y_train, X_val, y_val in [
    ("Condition Normalized", X_train_norm, y_train_norm, X_val_norm, y_val_norm),
    ("Raw Sensors", X_train_raw, y_train_raw, X_val_raw, y_val_raw)
]:

    print(f"\nTraining Random Forest - {name}")

    model = RandomForestRegressor(
        n_estimators=80,
        max_depth=18,
        random_state=42,
        n_jobs=-1
    )

    model.fit(X_train, y_train)

    predictions = model.predict(X_val)

    mae = mean_absolute_error(y_val, predictions)
    rmse = np.sqrt(mean_squared_error(y_val, predictions))

    errors = predictions - y_val.to_numpy()

    nasa_score = np.sum(
        np.where(
            errors < 0,
            np.exp(-errors / 13) - 1,
            np.exp(errors / 10) - 1
        )
    )

    results.append({
        "Approach": name,
        "MAE": mae,
        "RMSE": rmse,
        "NASA_Score": nasa_score
    })

    filename = name.lower().replace(" ", "_")
    joblib.dump(model, MODEL_DIR / f"rf_fd002_{filename}.pkl")

print("\nNORMALIZATION COMPARISON")
print("------------------------")

results_df = pd.DataFrame(results)
print(results_df.round(2).to_string(index=False))

results_df.to_csv(
    DATA_DIR / "fd002_normalization_comparison.csv",
    index=False
)

print("\nComparison saved successfully!")
