
import pandas as pd
import numpy as np
import joblib

from pathlib import Path
from sklearn.metrics import mean_absolute_error, mean_squared_error

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data" / "processed"
MODEL_DIR = PROJECT_ROOT / "models"

# 1. Load validation datasets
val_features = pd.read_csv(
    DATA_DIR / "validation_FD002_features.csv"
)

val_normalized = pd.read_csv(
    DATA_DIR / "validation_FD002_safe_normalized.csv"
)

# 2. Prepare normalized final observations
final_normalized = (
    val_features.sort_values(["engine_id", "cycle"])
    .groupby("engine_id")
    .tail(1)
    .sort_values("engine_id")
    .reset_index(drop=True)
)

normalized_sensors = [
    f"sensor_{i}_normalized" for i in range(1, 22)
]

normalized_features = (
    normalized_sensors
    + [f"{s}_rolling_mean" for s in normalized_sensors]
    + [f"{s}_rolling_std" for s in normalized_sensors]
    + [f"{s}_trend" for s in normalized_sensors]
    + ["cycle", "op_setting_1", "op_setting_2", "op_setting_3"]
)

X_norm = final_normalized[normalized_features]
y_true = final_normalized["RUL"].to_numpy()

# 3. Create raw sensor rolling features
raw_sensors = [f"sensor_{i}" for i in range(1, 22)]

raw_data = val_normalized.sort_values(
    ["engine_id", "cycle"]
).copy()

for sensor in raw_sensors:

    grouped = raw_data.groupby("engine_id")[sensor]

    raw_data[f"{sensor}_rolling_mean"] = grouped.transform(
        lambda x: x.rolling(window=3).mean()
    )

    raw_data[f"{sensor}_rolling_std"] = grouped.transform(
        lambda x: x.rolling(window=3).std()
    )

    raw_data[f"{sensor}_trend"] = grouped.diff()

# 4. Remove incomplete rolling windows
raw_data = raw_data.dropna().copy()

# 5. Select final observation of each engine
final_raw = (
    raw_data.sort_values(["engine_id", "cycle"])
    .groupby("engine_id")
    .tail(1)
    .sort_values("engine_id")
    .reset_index(drop=True)
)

raw_features = (
    raw_sensors
    + [f"{s}_rolling_mean" for s in raw_sensors]
    + [f"{s}_rolling_std" for s in raw_sensors]
    + [f"{s}_trend" for s in raw_sensors]
    + ["cycle", "op_setting_1", "op_setting_2", "op_setting_3"]
)

X_raw = final_raw[raw_features]

# 6. Verify engine alignment
assert (
    final_normalized["engine_id"].tolist()
    == final_raw["engine_id"].tolist()
), "Engine order mismatch!"

assert len(X_norm) == len(X_raw) == len(y_true)

# 7. Load trained models
models = {
    "Condition Normalized": joblib.load(
        MODEL_DIR / "rf_fd002_condition_normalized.pkl"
    ),
    "Raw Sensors": joblib.load(
        MODEL_DIR / "rf_fd002_raw_sensors.pkl"
    )
}

# 8. Evaluate both models
results = []

print("\nFD002 FINAL-CYCLE EVALUATION")
print("----------------------------")
print("Validation engines:", len(y_true))

for name, model in models.items():

    X = X_norm if name == "Condition Normalized" else X_raw

    predictions = model.predict(X)

    errors = predictions - y_true

    mae = mean_absolute_error(y_true, predictions)
    rmse = np.sqrt(mean_squared_error(y_true, predictions))

    nasa_score = np.sum(
        np.where(
            errors < 0,
            np.exp(-errors / 13) - 1,
            np.exp(errors / 10) - 1
        )
    )

    results.append({
        "Model": name,
        "MAE": mae,
        "RMSE": rmse,
        "NASA_Score": nasa_score
    })

    print(f"\n{name}")
    print("MAE:", round(mae, 2))
    print("RMSE:", round(rmse, 2))
    print("NASA Score:", round(nasa_score, 2))

# 9. Save comparison
results_df = pd.DataFrame(results)

print("\nFINAL COMPARISON")
print("----------------")
print(results_df.round(2).to_string(index=False))

results_df.to_csv(
    DATA_DIR / "fd002_final_cycle_comparison.csv",
    index=False
)

print("\nResults saved successfully!")
