
import pandas as pd
import numpy as np
import joblib

from pathlib import Path
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error

PROJECT_ROOT = Path(__file__).resolve().parents[1]

RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
MODEL_DIR = PROJECT_ROOT / "models"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
MODEL_DIR.mkdir(parents=True, exist_ok=True)

# 1. Dataset columns
columns = (
    ["engine_id", "cycle"]
    + [f"op_setting_{i}" for i in range(1, 4)]
    + [f"sensor_{i}" for i in range(1, 22)]
)

sensors = [f"sensor_{i}" for i in range(1, 22)]
settings = [f"op_setting_{i}" for i in range(1, 4)]

# 2. Load FD002 training and test data
train = pd.read_csv(
    RAW_DIR / "train_FD002.txt",
    sep=r"\s+",
    header=None
)
train.columns = columns

test = pd.read_csv(
    RAW_DIR / "test_FD002.txt",
    sep=r"\s+",
    header=None
)
test.columns = columns

actual_rul = pd.read_csv(
    RAW_DIR / "RUL_FD002.txt",
    sep=r"\s+",
    header=None
).iloc[:, 0].to_numpy()

train = train.sort_values(["engine_id", "cycle"]).reset_index(drop=True)
test = test.sort_values(["engine_id", "cycle"]).reset_index(drop=True)

print("\nFD002 NASA TEST EVALUATION")
print("--------------------------")
print("Training observations:", len(train))
print("Training engines:", train["engine_id"].nunique())
print("Test observations:", len(test))
print("Test engines:", test["engine_id"].nunique())
print("RUL labels:", len(actual_rul))

# 3. Learn operating conditions using training data only
scaler = StandardScaler()

train_settings = scaler.fit_transform(train[settings])

kmeans = KMeans(
    n_clusters=6,
    random_state=42,
    n_init=10
)

train["operating_condition"] = kmeans.fit_predict(train_settings)

test_settings = scaler.transform(test[settings])

test["operating_condition"] = kmeans.predict(test_settings)

# 4. Calculate sensor statistics from training data
condition_stats = {}

for sensor in sensors:

    stats = train.groupby("operating_condition")[sensor].agg(
        ["mean", "std"]
    )

    condition_stats[sensor] = stats

# 5. Normalize sensors using training statistics
def normalize_sensors(data):

    data = data.copy()

    for sensor in sensors:

        stats = condition_stats[sensor]

        means = data["operating_condition"].map(stats["mean"])
        stds = data["operating_condition"].map(stats["std"])

        stds = stds.replace(0, 1).fillna(1)

        data[f"{sensor}_normalized"] = (
            data[sensor] - means
        ) / stds

    return data


train = normalize_sensors(train)
test = normalize_sensors(test)

# 6. Feature engineering
normalized_sensors = [
    f"{sensor}_normalized" for sensor in sensors
]

def create_features(data):

    data = data.sort_values(
        ["engine_id", "cycle"]
    ).copy()

    for sensor in normalized_sensors:

        grouped = data.groupby("engine_id")[sensor]

        data[f"{sensor}_rolling_mean"] = grouped.transform(
            lambda x: x.rolling(window=3).mean()
        )

        data[f"{sensor}_rolling_std"] = grouped.transform(
            lambda x: x.rolling(window=3).std()
        )

        data[f"{sensor}_trend"] = grouped.diff()

    data = data.dropna().copy()

    return data


train_features = create_features(train)
test_features = create_features(test)

# 7. Generate training RUL labels
max_cycles = train.groupby("engine_id")["cycle"].max()

train_features["RUL"] = (
    train_features["engine_id"].map(max_cycles)
    - train_features["cycle"]
)

# 8. Select model features
feature_columns = (
    normalized_sensors
    + [f"{s}_rolling_mean" for s in normalized_sensors]
    + [f"{s}_rolling_std" for s in normalized_sensors]
    + [f"{s}_trend" for s in normalized_sensors]
    + settings
    + ["cycle"]
)

X_train = train_features[feature_columns]
y_train = train_features["RUL"]

# 9. Train final Random Forest model
print("\nTraining final Random Forest model...")

model = RandomForestRegressor(
    n_estimators=80,
    max_depth=18,
    random_state=42,
    n_jobs=-1
)

model.fit(X_train, y_train)

print("Training completed!")
print("Training feature count:", len(feature_columns))

# 10. Select the last available observation per test engine
final_test = (
    test_features.sort_values(["engine_id", "cycle"])
    .groupby("engine_id")
    .tail(1)
    .sort_values("engine_id")
    .reset_index(drop=True)
)

X_test = final_test[feature_columns]

# 11. Predict RUL
predictions = model.predict(X_test)

if len(predictions) != len(actual_rul):
    raise ValueError(
        "Prediction count does not match NASA RUL label count!"
    )

# 12. Evaluate
errors = predictions - actual_rul

mae = mean_absolute_error(actual_rul, predictions)

rmse = np.sqrt(
    mean_squared_error(actual_rul, predictions)
)

nasa_score = np.sum(
    np.where(
        errors < 0,
        np.exp(-errors / 13) - 1,
        np.exp(errors / 10) - 1
    )
)

print("\nFD002 NASA TEST RESULTS")
print("-----------------------")
print("Test engines:", len(predictions))
print("MAE:", round(mae, 2))
print("RMSE:", round(rmse, 2))
print("NASA Score:", round(nasa_score, 2))

# 13. Save predictions
results = pd.DataFrame({
    "engine_id": final_test["engine_id"],
    "actual_RUL": actual_rul,
    "predicted_RUL": predictions,
    "error": errors
})

results.to_csv(
    PROCESSED_DIR / "fd002_nasa_test_predictions.csv",
    index=False
)

# 14. Save final model and preprocessing objects
joblib.dump(
    model,
    MODEL_DIR / "random_forest_fd002_final.pkl"
)

joblib.dump(
    scaler,
    MODEL_DIR / "fd002_final_condition_scaler.pkl"
)

joblib.dump(
    kmeans,
    MODEL_DIR / "fd002_final_condition_kmeans.pkl"
)

joblib.dump(
    condition_stats,
    MODEL_DIR / "fd002_final_condition_stats.pkl"
)

print("\nSaved:")
print("- fd002_nasa_test_predictions.csv")
print("- random_forest_fd002_final.pkl")
print("- FD002 preprocessing objects")

print("\nFirst 10 predictions:")
print(results.head(10).round(2).to_string(index=False))
